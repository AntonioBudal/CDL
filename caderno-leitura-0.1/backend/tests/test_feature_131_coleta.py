"""Coletor (spec 131): linha de produção inteira contra uma fonte falsa, sem rede, sem Edge e sem o acervo."""
from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from datetime import UTC, datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.library import catalog
from app.library.catalog import PersonInput
from app.library.collector import pipeline, subjects
from app.library.collector.settings import SourceState, get_source_state, save_source_state
from app.library.models import CollectItem, CollectRun, LibraryFile, Work
from tests.collector_support import book_html, candidate, image_bytes, lab, library, library_template, package  # noqa: F401


def stages(lab):
    with lab.library.session() as s:
        return dict(s.execute(select(CollectItem.stage, func.count()).group_by(CollectItem.stage)).tuples().all())


def items(lab):
    with lab.library.session() as s:
        return {i.code: i for i in s.scalars(select(CollectItem))}


def last_run(lab):
    with lab.library.session() as s:
        return s.scalars(select(CollectRun).order_by(CollectRun.id.desc())).first()


def test_semana_com_300_livros_cumpre_meta_e_pesos(lab):
    languages = ["pt"] * 80 + ["en"] * 80 + ["es"] * 50 + ["fr"] * 50 + ["it"] * 20 + ["de"] * 2 + ["fi"] * 18
    lab.books = [candidate(i + 1, language) for i, language in enumerate(languages)]
    lab.configure(weekly_goal=40)
    lab.week(scheduled=True)
    with lab.library.session() as s:
        got = Counter(s.scalars(select(Work.language).where(Work.status == "publicada")))
    assert sum(got.values()) == 40
    assert got["pt"] in (12, 13) and got["en"] in (10, 11) and got["de"] == 2 and got["fi"] == 2
    before = list(lab.requests)
    lab.later(days=1)
    lab.week(scheduled=True)  # a meta já foi atingida: nada novo até segunda-feira
    assert lab.requests == before and stages(lab) == {"publicada": 40}
    lab.later(days=6)
    lab.week(scheduled=True)
    assert stages(lab) == {"publicada": 80}
    assert len([r for r in lab.requests if r != "catalogo"]) == len(set(lab.requests) - {"catalogo"}) == 80
    assert lab.requests.count("catalogo") == 2


def test_livro_publicado_fica_completo_e_sem_restos(lab):
    lab.codes(1)
    with lab.library.session() as s:
        work = s.scalars(select(Work)).one()
        assert (work.status, work.source, work.source_id, work.rights_basis) == ("publicada", "falsa", "1", "dominio_publico")
        assert work.source_name == "Fonte Fictícia" and s.scalars(select(LibraryFile)).one().is_generated
    folder = lab.library.folder
    assert (folder / "html" / "falsa-1.zip").is_file()
    assert not (folder / "coletor" / "falsa" / "livros" / "1").exists()
    page = lab.library.client.get("/api/biblioteca/obras").json()
    assert [w["title"] for w in page["items"]] == ["Livro de Teste 1"]
    assert lab.library.acervo_queries == [] or not any("INSERT" in q for q in lab.library.acervo_queries)


@pytest.mark.parametrize("method", ["_fetch", "_clean", "_convert", "_register", "_finish"])
@pytest.mark.parametrize("moment", ["antes", "depois"])
def test_queda_em_qualquer_etapa_continua_de_onde_parou(lab, monkeypatch, method, moment):
    original = getattr(pipeline.Collector, method)

    def crash(self, item, folder):
        if moment == "depois":
            original(self, item, folder)
        raise KeyboardInterrupt

    monkeypatch.setattr(pipeline.Collector, method, crash)
    with pytest.raises(KeyboardInterrupt):
        lab.codes(1)
    monkeypatch.setattr(pipeline.Collector, method, original)
    lab.week(scheduled=False)
    assert stages(lab) == {"publicada": 5}
    assert lab.requests.count("1.zip") == 1  # nunca repete o download
    with lab.library.session() as s:
        assert s.scalar(select(func.count()).select_from(Work)) == s.scalar(select(func.count()).select_from(LibraryFile)) == 5


def test_falha_passageira_tenta_tres_vezes_com_espera_crescente(lab):
    lab.books = [candidate(1)]
    lab.answers["1.zip"] = lambda: httpx.Response(503)
    lab.week()
    lab.week()  # no mesmo dia não insiste
    assert lab.requests.count("1.zip") == 1 and items(lab)["1"].stage == "candidata"
    lab.later(days=1)
    lab.week()
    lab.later(days=1)
    lab.week()
    assert lab.requests.count("1.zip") == 2
    lab.later(days=1)
    lab.week()
    assert lab.requests.count("1.zip") == 3 and items(lab)["1"].stage == "falhou" and "503" in items(lab)["1"].reason


def test_403_para_a_fonte_ate_religar_e_429_espera(lab):
    lab.answers["1.zip"] = lambda: httpx.Response(403)
    lab.week()
    assert lab.requests == ["catalogo", "1.zip"] and "403" in last_run(lab).outcome
    lab.later(days=1)
    lab.week()
    assert lab.requests == ["catalogo", "1.zip"]
    with lab.library.session() as s:
        assert get_source_state(s, "falsa").blocked
        save_source_state(s, "falsa", SourceState(catalog_checked_at=lab.now))
        s.commit()
    lab.answers["1.zip"] = [lambda: httpx.Response(429, headers={"Retry-After": "86400"}), package()]
    lab.now = datetime.now(UTC)
    lab.week()
    assert lab.requests.count("1.zip") == 2 and items(lab)["1"].attempts == 0
    lab.later(hours=2)
    lab.week()
    assert lab.requests.count("1.zip") == 2
    lab.later(days=2)
    lab.week()
    assert stages(lab) == {"publicada": 5}


def test_direitos_duvidosos_vao_para_conferencia_e_nunca_sozinhos(lab):
    author = PersonInput("Ana Fictícia", "autor", 1850, 1908)
    lab.books = [
        candidate(1), candidate(2, people=[author, PersonInput("Rita Recente", "tradutor", 1890, 1960)]),
        candidate(3, people=[author, PersonInput("Rui Sem Data", "tradutor")]), candidate(4, refusal="Não é um livro de texto."),
        candidate(5, doubts=["Parece tradução, mas a fonte não informa o tradutor."]),
    ]
    lab.week()
    assert {k: v.stage for k, v in items(lab).items()} == {"1": "publicada"}
    lab.configure(review_quota=5)
    lab.later(days=7)
    lab.week()
    assert {k: v.stage for k, v in items(lab).items()} == {"1": "publicada"}  # sem vaga nova, nada a conferir
    lab.books.append(candidate(6))
    lab.later(days=7)
    lab.week()
    got = {k: v.stage for k, v in items(lab).items()}
    assert got == {"1": "publicada", "6": "publicada", "3": "conferencia", "5": "conferencia"}  # o de 1960 só espera a data
    assert "falta o ano da morte" in items(lab)["3"].reason
    lab.codes(2, 4)
    assert items(lab)["2"].stage == "conferencia" and "1960" in items(lab)["2"].reason
    assert items(lab)["4"].stage == "recusada"
    assert lab.library.client.get("/api/biblioteca/obras").json()["total"] == 2


def test_autor_que_escreve_em_outra_lingua_indica_traducao_sem_tradutor(lab):
    foreign = [PersonInput("Eugênio Estrangeiro", "autor", 1820, 1876)]
    translator = PersonInput("Tomás Livre", "tradutor", 1850, 1920)
    lab.books = [*(candidate(i, "fr", people=foreign) for i in (1, 2, 3)), candidate(4, "es", people=foreign),
                 candidate(5, "es", people=[*foreign, translator]), candidate(6, "pt"),
                 # Sem maioria clara, a língua do autor não prova nada.
                 *(candidate(i, "en", people=[PersonInput("Ida Bilíngue", "autor", 1820, 1876)]) for i in (7, 8)),
                 candidate(9, "pt", people=[PersonInput("Ida Bilíngue", "autor", 1820, 1876)])]
    lab.configure(review_quota=5)
    lab.week()
    got = items(lab)
    assert got["4"].stage == "conferencia" and "Parece tradução" in got["4"].reason
    assert {k for k, v in got.items() if v.stage == "publicada"} == set("12356789")


def test_indice_antigo_e_refeito_sem_baixar_de_novo(lab):
    lab.week()
    with lab.library.session() as s:
        path = lab.collector(s).index_path
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join(['{"versao": 4}', *lines[1:]]), encoding="utf-8")
        assert lab.collector(s).refresh_catalog() is True
    assert lab.requests.count("catalogo") == 1


def test_virada_de_ano_publica_quem_esperava_a_data(lab):
    lab.books = [candidate(1, death=1956)]
    lab.codes(1)
    assert items(lab)["1"].stage == "conferencia"
    with lab.library.session() as s:
        assert pipeline.reevaluate(s, lab.now) == 0
        import app.library.catalog as module

        original = module.utc_now
        try:
            module.utc_now = lambda: datetime(2027, 1, 2, 12, tzinfo=UTC)
            assert pipeline.reevaluate(s, datetime(2027, 1, 2, 12, tzinfo=UTC)) == 1
        finally:
            module.utc_now = original
    assert items(lab)["1"].stage == "publicada"


def test_retirado_nunca_volta_e_decisao_do_administrador_vale(lab):
    lab.codes(1, 2)
    with lab.library.session() as s:
        works = {w.source_id: w for w in s.scalars(select(Work))}
        catalog.withdraw(s, works["1"], "Pedido de remoção")
        s.commit()
    assert items(lab)["1"].stage == "recusada"
    lab.later(days=7)
    lab.week()
    with lab.library.session() as s:
        pipeline.reevaluate(s, lab.now)
        assert s.scalars(select(Work.status).where(Work.source_id == "1")).one() == "retirada"
    assert lab.requests.count("1.zip") == 1


def test_piloto_espera_aprovacao_e_ligar_a_publicacao_libera(lab):
    lab.configure(auto_publish=False)
    lab.books.append(candidate(6, people=[PersonInput("Rui Sem Data", "autor")]))
    lab.codes(1, 2, 6)
    assert stages(lab) == {"conferencia": 3} and items(lab)["1"].reason == pipeline.WAITS_FOR_YOU
    lab.configure(auto_publish=True)
    with lab.library.session() as s:
        assert pipeline.reevaluate(s, lab.now) == 2
    assert items(lab)["6"].stage == "conferencia"


def test_sem_publicacao_automatica_a_meta_tambem_limita(lab):
    lab.configure(auto_publish=False, weekly_goal=2)
    lab.week()
    lab.week()
    assert stages(lab) == {"conferencia": 2}


def test_repetidos_ficam_com_o_mais_baixado_e_duplicata_de_outra_origem_vai_para_conferencia(lab):
    people = [PersonInput("Ana Fictícia", "autor", 1850, 1908)]
    lab.books = [candidate(1, people=people, title="Mesmo Título", downloads=5), candidate(2, people=people, title="Mesmo Título!", downloads=50)]
    lab.week()
    assert set(items(lab)) == {"2"}
    lab.library.add("Outro Livro", author="Beto Fictício", death=1900)
    lab.books.append(candidate(3, people=[PersonInput("Beto Fictício", "autor", None, 1900)], title="Outro livro"))
    lab.later(days=7)  # o catálogo da fonte só é relido uma vez por semana
    lab.codes(3)
    assert items(lab)["3"].stage == "conferencia" and "repetido" in items(lab)["3"].reason


def test_livro_sem_categoria_espera_o_mapa_e_a_decisao_vale_para_os_outros(lab):
    odd = [("lcsh", "Assunto Fictício -- Portugal"), ("lcsh", "Assunto Fictício")]
    lab.books = [candidate(1, subjects=odd), candidate(2, subjects=odd), candidate(3)]
    lab.week()
    assert stages(lab) == {"conferencia": 2, "publicada": 1} and "categoria" in items(lab)["1"].reason
    with lab.library.session() as s:
        assert subjects.queue(s) == [("lcsh", "Assunto Fictício", 2)]
        manual = s.scalars(select(Work).where(Work.source_id == "2")).one()
        from app.library.terms import set_work_terms

        set_work_terms(s, manual, [lab.library.term(s, "categoria", "poesia")])
        term = lab.library.term(s, "categoria", "economia")
        changed = subjects.decide(s, "lcsh", "assunto fictício", [term])
        s.commit()
        assert len(changed) == 1  # o classificado à mão fica como está
        assert pipeline.reevaluate(s, lab.now, None) == 2
        slugs = {w.source_id: {x.term.slug for x in w.term_links if x.is_direct} for w in s.scalars(select(Work))}
        assert slugs["1"] == {"economia", "portugal"} and slugs["2"] == {"poesia"}
        assert subjects.queue(s) == []


def test_pacote_perigoso_e_recusado_e_o_resto_segue(lab):
    lab.answers["1.zip"] = package(files={"../fora.txt": b"x"})
    lab.answers["2.zip"] = b"nao e zip"
    lab.week()
    assert stages(lab) == {"recusada": 2, "publicada": 3}
    assert not list(lab.library.folder.rglob("fora.txt"))


def test_alerta_da_limpeza_impede_a_publicacao(lab):
    lab.answers["1.zip"] = package(book_html("<p>O Project Gutenberg aparece aqui no meio.</p>" + "<p>texto fictício longo </p>" * 200))
    lab.codes(1)
    assert items(lab)["1"].stage == "conferencia" and "Project Gutenberg" in items(lab)["1"].reason


def test_horario_pausa_memoria_e_espaco(lab, monkeypatch):
    lab.configure(start_hour=2, end_hour=6)
    lab.now = lab.now.astimezone().replace(hour=12).astimezone(UTC)
    lab.week(scheduled=True)
    assert lab.requests == [] and "horário" in last_run(lab).outcome
    lab.now = lab.now.astimezone().replace(hour=3).astimezone(UTC)
    lab.configure(weekly_enabled=False)
    lab.week(scheduled=True)
    assert lab.requests == [] and "desligada" in last_run(lab).outcome
    lab.week(memory=lambda mb: False)
    assert lab.requests == [] and "memória" in last_run(lab).outcome
    monkeypatch.setattr(pipeline.resources, "room_for_book", lambda *a: False)
    lab.week()
    assert lab.requests == ["catalogo"] and "espaço" in last_run(lab).outcome
    assert {i.stage for i in items(lab).values()} == {"candidata"}


def test_simulacao_nao_baixa_livros_nem_publica(lab):
    lab.books.append(candidate(9, people=[PersonInput("Rui Sem Data", "autor")]))
    lab.configure(review_quota=3)
    with lab.library.session() as s:
        result = lab.collector(s).simulate()
    assert lab.requests == ["catalogo"] and stages(lab) == {}
    assert result["escolhidos_por_lingua"] == {"pt": 5} and result["livres"] == {"pt": 5} and result["em_espera"] == {"pt": 1}
    assert [r["codigo"] for r in result["escolhidos"] if r["conferir"]] == ["9"]
    run = last_run(lab)
    assert run.kind == "simulacao" and json.loads(run.report)["temas"] == {"amor": 5}


def test_relatorios_velhos_somem_e_nao_guardam_texto(lab):
    lab.week()
    assert "Era uma vez" not in last_run(lab).report
    lab.later(days=91)
    lab.week()
    with lab.library.session() as s:
        assert s.scalar(select(func.count()).select_from(CollectRun)) == 1


def test_semana_comeca_na_segunda_feira():
    now = datetime(2026, 12, 23, 15, tzinfo=UTC)
    start = pipeline.week_start(now).astimezone()
    assert (start.weekday(), start.hour, start.minute) == (0, 0, 0) and timedelta(0) < now - start < timedelta(days=7)
    assert pipeline.week_start(start) == start and pipeline.week_start(start - timedelta(seconds=1)) < start


def test_comando_real_nao_abre_o_banco_do_acervo(library, tmp_path):  # noqa: F811
    """SC-007: num processo de verdade, nenhum arquivo do acervo é criado nem aberto."""
    acervo = tmp_path / "acervo-proibido.db"
    code = ("import sys, sqlite3; opened = []\n"
            "sys.addaudithook(lambda e, a: opened.append(str(a[0])) if e in ('sqlite3.connect', 'open') and a else None)\n"
            "from app.library.collector.__main__ import main\n"
            "main(['estado']); main(['reavaliar'])\n"
            "print('ACERVO' if any('acervo-proibido' in x for x in opened) else 'LIMPO', any('catalogo.db' in x for x in opened))")
    import os

    env = {**os.environ, "CADERNO_DATABASE_PATH": str(acervo), "LEITORUM_LIBRARY": "on", "LEITORUM_LIBRARY_DIR": str(library.folder),
           "PYTHONIOENCODING": "utf-8"}
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", env=env, timeout=90)
    assert result.stdout.strip().endswith("LIMPO True"), result.stdout + result.stderr
    assert not acervo.exists()


def test_imagem_que_falta_no_pacote_e_buscada_uma_a_uma(lab):
    body = "".join(f"<h2>Capítulo {i}</h2><p>{'Texto fictício de teste. ' * 60}</p>" for i in range(4))
    lab.answers = {"1.zip": package(book_html('<img src="images/a.png"><img src="images/b.png">' + body)),
                   "2.zip": package(book_html('<img src="images/a.png"><img src="images/sumiu.png">' + body)),
                   "3.zip": package(book_html("".join(f'<img src="images/x{i}.png">' for i in range(61)) + body)),
                   "images/a.png": image_bytes(), "images/b.png": image_bytes("JPEG"),
                   "images/sumiu.png": lambda: httpx.Response(404)}
    lab.codes(1, 2, 3)
    got = items(lab)
    assert got["1"].stage == "publicada" and json.loads(got["1"].alerts) == []
    assert got["2"].stage == "conferencia" and "Falta 1 imagem do livro." in got["2"].reason
    assert got["3"].stage == "conferencia" and "Faltam 61 imagens" in got["3"].reason
    assert not any(r.startswith("images/x") for r in lab.requests)


def test_livro_enorme_pede_mais_memoria(lab):
    asked = []
    lab.answers = {"1.zip": package(book_html(f"<p>{'Texto fictício de teste. ' * 100_000}</p>"))}
    lab.codes(1, memory=lambda mb: asked.append(mb) or mb <= 1536)
    item = items(lab)["1"]
    assert max(asked) > 1536 and item.stage == "limpa" and "Pouca memória" in item.reason and item.next_attempt_at
    assert lab.rendered == []


def test_livro_que_nao_cabe_no_computador_e_recusado_e_cede_a_vaga(lab, monkeypatch):
    monkeypatch.setattr(pipeline.resources, "largest_conversion", lambda: 1000)
    lab.answers = {"1.zip": package(book_html(f"<p>{'Texto fictício de teste. ' * 100_000}</p>"))}
    lab.codes(1, 2)
    got = items(lab)
    assert got["1"].stage == "recusada" and "grande demais" in got["1"].reason and got["1"].next_attempt_at is None
    assert got["2"].stage == "publicada"


def test_falta_de_memoria_nao_gasta_as_tentativas_do_livro(lab):
    lab.answers = {"1.zip": package(book_html(f"<p>{'Texto fictício de teste. ' * 100_000}</p>"))}
    for _ in range(pipeline.MAX_ATTEMPTS + 1):
        lab.codes(1, memory=lambda mb: mb <= 1536)
        item = items(lab)["1"]
        assert (item.stage, item.attempts) == ("limpa", 0) and "memória" in item.reason and item.next_attempt_at
