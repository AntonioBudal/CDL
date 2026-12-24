"""Coletor (spec 131), base: rede educada, escolha da semana, trava e leitura do catálogo. Tudo fictício e sem rede."""
from __future__ import annotations

import io
import sqlite3
import subprocess
import sys
import tarfile
from collections import Counter
from datetime import UTC, date, datetime, timedelta

import httpx
import pytest

from app.library.collector import http, resources
from app.library.collector.connector import Candidate, Limits, candidate_rights
from app.library.collector.gutenberg import GutenbergConnector, display_name, parse_record
from app.library.collector.selection import burst_corrections, Choice, choose, split_slots
from app.library.collector.settings import CollectorSettings
from app.library.rights import CONFERIR, LIVRE, RECUSADO
from tests.library_support import library, library_template  # noqa: F401

HOST = "livros.exemplo"
LIMITS = Limits(hosts=frozenset({HOST}), pause_seconds=5, max_bytes=1000)
TODAY = date(2026, 12, 23)


class Clock:
    def __init__(self):
        self.now, self.sleeps = 100.0, []

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def fetcher(handler, clock=None, limits=LIMITS):
    clock = clock or Clock()
    return http.Fetcher(limits, transport=httpx.MockTransport(handler), sleep=clock.sleep, clock=clock)


# ------------------------------------------------------------------------------------------------ rede

def test_download_identifica_o_robo_e_espera_entre_pedidos(tmp_path):
    clock, seen = Clock(), []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, content=b"conteudo", headers={"ETag": '"1"'})

    with fetcher(handler, clock) as f:
        first = f.download(f"https://{HOST}/a.zip", tmp_path / "a.zip")
        f.download(f"https://{HOST}/b.zip", tmp_path / "b.zip")
        clock.now += 60  # a conversão demorou: não precisa esperar mais
        f.download(f"https://{HOST}/c.zip", tmp_path / "c.zip")
    assert first.changed and first.size == 8 and first.etag == '"1"'
    assert (tmp_path / "a.zip").read_bytes() == b"conteudo"
    assert clock.sleeps == [5]
    agent = seen[0].headers["user-agent"]
    assert agent.startswith("LeitorumBot/") and "leitorum.com/biblioteca/sobre" in agent and "@" not in agent
    assert not {"cookie", "authorization", "referer", "from"} & set(seen[0].headers)
    assert not list(tmp_path.glob("*.parte"))


@pytest.mark.parametrize("url", [
    f"http://{HOST}/a", "https://outro.exemplo/a", f"https://{HOST}.outro.exemplo/a", f"https://{HOST}:8443/a",
    f"https://eu:senha@{HOST}/a", "file:///c:/a", "https://127.0.0.1/a",
])
def test_so_https_e_so_dominios_da_fonte_tambem_no_redirecionamento(tmp_path, url):
    calls = []

    def handler(request):
        calls.append(str(request.url))
        return httpx.Response(302, headers={"Location": url})

    with fetcher(handler) as f:
        with pytest.raises(http.FetchError, match="domínios"):
            f.download(url, tmp_path / "x")
        assert calls == []
        with pytest.raises(http.FetchError, match="domínios"):
            f.download(f"https://{HOST}/inicio", tmp_path / "x")
    assert calls == [f"https://{HOST}/inicio"]
    assert not (tmp_path / "x").exists()


def test_redirecionamento_permitido_tambem_espera_e_tem_limite(tmp_path):
    clock = Clock()
    with fetcher(lambda r: httpx.Response(302, headers={"Location": "/de-novo"}), clock) as f:
        with pytest.raises(http.FetchError, match="demais"):
            f.download(f"https://{HOST}/a", tmp_path / "x")
    assert clock.sleeps == [5] * http.MAX_REDIRECTS


def test_429_respeita_o_prazo_e_403_bloqueia_a_fonte(tmp_path):
    answers = iter([httpx.Response(429, headers={"Retry-After": "7200"}), httpx.Response(429), httpx.Response(403)])
    with fetcher(lambda r: next(answers)) as f:
        with pytest.raises(http.SourceBusy) as busy:
            f.download(f"https://{HOST}/a", tmp_path / "x")
        assert timedelta(minutes=115) < busy.value.retry_at - datetime.now(UTC) < timedelta(minutes=121)
        with pytest.raises(http.SourceBusy) as busy:
            f.download(f"https://{HOST}/a", tmp_path / "x")
        assert busy.value.retry_at - datetime.now(UTC) > timedelta(hours=23)
        with pytest.raises(http.SourceBlocked):
            f.download(f"https://{HOST}/a", tmp_path / "x")


def test_prazo_em_data_ou_invalido():
    now = datetime(2026, 12, 23, 12, tzinfo=UTC)
    assert http.retry_time("Wed, 23 Dec 2026 15:00:00 GMT", now) == now + timedelta(hours=3)
    assert http.retry_time("logo", now) == now + timedelta(days=1)
    assert http.retry_time("-5", now) == now + timedelta(minutes=1)
    assert http.retry_time("99999999999999999999", now) == now + timedelta(days=1)


def test_tamanho_maximo_declarado_ou_nao_e_queda_no_meio(tmp_path):
    def big():
        yield b"x" * 900
        yield b"x" * 900

    answers = iter([httpx.Response(200, content=b"x" * 1001), httpx.Response(200, content=big()),
                    httpx.Response(200, headers={"Content-Length": "50"}, content=iter([b"x" * 10])),
                    httpx.Response(503), httpx.Response(404)])
    target = tmp_path / "x"
    target.write_bytes(b"antigo")
    with fetcher(lambda r: next(answers)) as f:
        for error, text in ((http.FetchError, "tamanho"), (http.FetchError, "tamanho"),
                            (http.TemporaryError, "incompleto"), (http.TemporaryError, "503"), (http.FetchError, "404")):
            with pytest.raises(error, match=text):
                f.download(f"https://{HOST}/a", target)
    assert target.read_bytes() == b"antigo"
    assert not list(tmp_path.glob("*.parte"))


def test_catalogo_sem_mudanca_nao_baixa_de_novo(tmp_path):
    def handler(request):
        assert request.headers["if-none-match"] == '"v1"'
        return httpx.Response(304)

    with fetcher(handler) as f:
        assert f.download(f"https://{HOST}/c", tmp_path / "c", etag='"v1"').changed is False


# ------------------------------------------------------------------------------------------------ escolha

WEIGHTS = {"pt": 30, "en": 25, "es": 15, "fr": 15, "it": 5, "de": 5, "outras": 5}


def _books(language, count, start=0, theme=None):
    return [Choice(f"{language}{i}", language, 10_000 - i, frozenset({theme} if theme else ()))
            for i in range(start, start + count)]


def test_vagas_seguem_os_pesos_e_as_que_sobram_vao_para_as_outras():
    plenty = {g: 1000 for g in WEIGHTS}
    assert split_slots(100, WEIGHTS, plenty) == WEIGHTS
    slots = split_slots(100, WEIGHTS, {**plenty, "pt": 4, "it": 0})
    assert slots["pt"] == 4 and slots["it"] == 0 and sum(slots.values()) == 100
    assert split_slots(100, WEIGHTS, {"pt": 3, "en": 2}) == {**{g: 0 for g in WEIGHTS}, "pt": 3, "en": 2}
    assert sum(split_slots(7, WEIGHTS, plenty).values()) == 7


def test_escolha_e_repetivel_e_desconta_o_que_ja_foi_feito():
    books = [b for g in ("pt", "en", "es", "fr", "it", "de", "ru") for b in _books(g, 200)]
    first = choose(books, goal=100, weights=WEIGHTS)
    assert first == choose(reversed(books), goal=100, weights=WEIGHTS)
    assert Counter(b.language for b in first) == {"pt": 30, "en": 25, "es": 15, "fr": 15, "it": 5, "de": 5, "ru": 5}
    rest = choose(books, goal=100, weights=WEIGHTS, done={"pt": 30, "en": 10})
    assert Counter(b.language for b in rest) == {"en": 15, "es": 15, "fr": 15, "it": 5, "de": 5, "ru": 5}
    assert choose(books, goal=100, weights=WEIGHTS, done={"pt": 100}) == []


def test_um_terco_das_vagas_vai_para_temas_carentes():
    books = _books("pt", 100) + _books("pt", 40, 5000, "genealogia") + _books("pt", 40, 6000, "xadrez")
    chosen = choose(books, goal=30, weights={"pt": 1}, theme_counts={"xadrez": 50})
    themes = Counter(t for b in chosen for t in b.themes)
    assert themes == {"genealogia": 5} and len(chosen) == 30  # parou ao chegar a 5 livros do tema
    assert sum(1 for b in chosen if not b.themes) == 25


def test_configuracao_recusa_pressa_e_pesos_vazios():
    assert CollectorSettings().weekly_enabled is False and CollectorSettings().auto_publish is False
    for bad in ({"pause_seconds": 1}, {"weights": {"pt": 0}}, {"weights": {}}, {"weekly_goal": 0}, {"x": 1}):
        with pytest.raises(ValueError):
            CollectorSettings(**bad)


# ------------------------------------------------------------------------------------------------ catálogo

def person(tag, name, birth=None, death=None):
    years = "".join(f"<pgterms:{k}>{v}</pgterms:{k}>" for k, v in (("birthdate", birth), ("deathdate", death)) if v)
    return f"<{tag}><pgterms:agent><pgterms:name>{name}</pgterms:name>{years}</pgterms:agent></{tag}>"


def subject(value, scheme="LCSH"):
    return (f'<dcterms:subject><rdf:Description><dcam:memberOf rdf:resource="http://purl.org/dc/terms/{scheme}"/>'
            f"<rdf:value>{value}</rdf:value></rdf:Description></dcterms:subject>")


def shelf(value):
    return f"<pgterms:bookshelf><rdf:Description><rdf:value>{value}</rdf:value></rdf:Description></pgterms:bookshelf>"


def rdf(code="1", *, title="Livro de Teste", language="pt", people=None, subjects="", kind="Text", extra="",
        rights="Public domain in the USA.", size=5000, archive=True) -> bytes:
    people = person("dcterms:creator", "Fictícia, Ana", 1850, 1908) if people is None else people
    file = (f'<dcterms:hasFormat><pgterms:file rdf:about="https://www.gutenberg.org/cache/epub/{code}/pg{code}-h.zip">'
            f"<dcterms:extent>{size}</dcterms:extent></pgterms:file></dcterms:hasFormat>") if archive else ""
    return f"""<?xml version="1.0" encoding="utf-8"?><rdf:RDF xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:pgterms="http://www.gutenberg.org/2009/pgterms/" xmlns:dcam="http://purl.org/dc/dcam/"
 xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:marcrel="http://id.loc.gov/vocabulary/relators/">
<pgterms:ebook rdf:about="ebooks/{code}"><dcterms:title>{title}</dcterms:title><dcterms:rights>{rights}</dcterms:rights>
<pgterms:downloads>77</pgterms:downloads>{people}{subjects}{extra}
<dcterms:language><rdf:Description><rdf:value>{language}</rdf:value></rdf:Description></dcterms:language>
<dcterms:type><rdf:Description><rdf:value>{kind}</rdf:value></rdf:Description></dcterms:type>{file}
</pgterms:ebook></rdf:RDF>""".encode()


def test_ficha_vira_candidato():
    c = parse_record(rdf("42", title="Livro de Teste\nou o segundo título", subjects=subject("Genealogy") + subject("CS", "LCC"),
                         extra="<pgterms:marc260>Lisboa: Editora Fictícia, 1899.</pgterms:marc260>"))
    assert (c.code, c.title, c.subtitle, c.language, c.year, c.downloads) == (
        "42", "Livro de Teste", "ou o segundo título", "pt", 1899, 77)
    assert (c.people[0].name, c.people[0].role, c.people[0].birth_year, c.people[0].death_year) == (
        "Ana Fictícia", "autor", 1850, 1908)
    assert c.people[0].aliases == "Fictícia, Ana"
    assert c.subjects == [("lcsh", "Genealogy"), ("lcc", "CS")]
    assert c.file_url == "https://gutenberg.pglaf.org/cache/epub/42/pg42-h.zip"
    assert Candidate.from_dict(c.to_dict()) == c
    assert candidate_rights(c, TODAY).status == LIVRE


@pytest.mark.parametrize("title", ["Livro de Teste : $b um subtítulo", "Livro de Teste\r\num subtítulo"])
def test_subtitulo_nao_leva_codigo_de_biblioteca(title):
    c = parse_record(rdf(title=title))
    assert (c.title, c.subtitle) == ("Livro de Teste", "um subtítulo")


@pytest.mark.parametrize("name,shown", [
    ("Forster, E. M. (Edward Morgan)", "E. M. Forster"), ("Machado de Assis", "Machado de Assis"),
    ("Holmes, Oliver Wendell, Jr.", "Oliver Wendell Holmes Jr."), ("Tolstoy, Leo, graf", "Leo Tolstoy"),
    ("Homer", "Homer"), ("Silva, Filho", "Silva Filho"),
    ("Marcus Aurelius, Emperor of Rome", "Marcus Aurelius"), ("Luís I, Rei de Portugal", "Luís I"), ("Pliny, the Elder", "Pliny the Elder"),
    ("Lucian, of Samosata", "Lucian of Samosata"), ("Oliphant, Mrs. (Margaret)", "Mrs. Oliphant"), ("Sade, marquis de", "marquis de Sade"),
    ("Almeida Garrett, João Batista de Almeida Garrett", "João Batista de Almeida Garrett"),
])
def test_nome_na_ordem_natural(name, shown):
    assert display_name(name) == shown


AUTHOR = person("dcterms:creator", "Fictícia, Ana", 1850, 1908)
RIGHTS_CASES = [
    (rdf(), LIVRE), (rdf(rights="Copyrighted."), RECUSADO), (rdf(rights=""), RECUSADO), (rdf(kind="Sound"), RECUSADO),
    (rdf(archive=False), RECUSADO), (rdf(size=61 * 1024 * 1024), RECUSADO), (rdf(title=" "), RECUSADO),
    (rdf(people=AUTHOR + person("marcrel:trl", "Livre, Tomás", 1840, 1920)), LIVRE),
    (rdf(people=AUTHOR + person("marcrel:trl", "Recente, Rita", 1890, 1960)), CONFERIR),
    (rdf(people=AUTHOR + person("marcrel:trl", "Sem Data, Rui")), CONFERIR),
    (rdf(people=AUTHOR + person("marcrel:ill", "Recente, Rita", 1890, 1970)), CONFERIR),
    (rdf(people=AUTHOR + person("marcrel:aui", "Recente, Rita", 1890, 1970)), CONFERIR),
    (rdf(people=AUTHOR + person("marcrel:xyz", "Recente, Rita", 1890, 1970)), CONFERIR),
    (rdf(people=AUTHOR + person("marcrel:pbl", "Editora Fictícia")), LIVRE),
    (rdf(people=AUTHOR + '<marcrel:trl rdf:resource="2009/agents/9"/>'), CONFERIR),
    (rdf(people=person("dcterms:creator", "Anonymous")), CONFERIR), (rdf(people=""), CONFERIR),
    (rdf(people=person("dcterms:creator", "Fictícia, Ana", 1880, 1955)), LIVRE),
    (rdf(people=person("dcterms:creator", "Fictícia, Ana", 1880, 1956)), CONFERIR),
    (rdf(language="en", subjects=subject("PQ", "LCC")), CONFERIR), (rdf(language="fr", subjects=subject("PQ", "LCC")), LIVRE),
    (rdf(subjects=subject("Russian fiction -- Translations into Portuguese")), CONFERIR),
    (rdf(title="Contos\ntraduzidos do russo"), CONFERIR),
    (rdf(language="en", subjects=subject("PQ", "LCC"), people=AUTHOR + person("marcrel:trl", "Livre, Tomás", 1840, 1920)), LIVRE),
    # Tradução sem tradutor na ficha: a classe PQ junta francês, italiano, espanhol e português; a estante diz a origem.
    (rdf(language="es", subjects=subject("PQ", "LCC") + shelf("Category: French Literature")), CONFERIR),
    (rdf(language="fr", subjects=subject("PQ", "LCC") + shelf("Category: French Literature")), LIVRE),
    (rdf(language="pt", subjects=shelf("Category: British Literature")), CONFERIR),
    # Autor da Antiguidade em língua moderna, o grego de hoje incluído.
    (rdf(language="en", people=person("dcterms:creator", "Antigo, Marco", 121, 180), subjects=subject("B", "LCC")), CONFERIR),
    (rdf(language="el", people=person("dcterms:creator", "Antigo, Platão", -428, -348), subjects=subject("PA", "LCC")), CONFERIR),
    (rdf(language="la", people=person("dcterms:creator", "Antigo, Marco", 121, 180)), LIVRE),
    (rdf(language="zh", people=person("dcterms:creator", "Antigo, Tao", 365, 427)), LIVRE),
]


@pytest.mark.parametrize("data,expected", RIGHTS_CASES)
def test_regra_de_direitos_sobre_a_ficha(data, expected):
    assert candidate_rights(parse_record(data), TODAY).status == expected


def test_virada_de_ano_libera_quem_esperava():
    c = parse_record(rdf(people=person("dcterms:creator", "Fictícia, Ana", 1880, 1956)))
    assert candidate_rights(c, date(2026, 12, 31)).status == CONFERIR
    assert candidate_rights(c, date(2027, 1, 1)).status == LIVRE


def test_ficha_maliciosa_ou_quebrada_e_ignorada(tmp_path):
    bomb = rdf().replace(b"<rdf:RDF", b'<!DOCTYPE a [<!ENTITY x "y">]><rdf:RDF', 1)
    assert parse_record(bomb) is None and parse_record(b"<rdf") is None and parse_record(b"") is None
    path = tmp_path / "c.tar.bz2"
    with tarfile.open(path, "w:bz2") as archive:
        for name, data in (("cache/epub/1/pg1.rdf", rdf("1")), ("cache/epub/2/pg2.rdf", bomb), ("leia.txt", b"x"),
                           ("cache/epub/3/pg3.rdf", rdf("3"))):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    assert [c.code for c in GutenbergConnector().list_candidates(path)] == ["1", "3"]


# ------------------------------------------------------------------------------------------------ trava e banco

def test_segunda_execucao_nao_entra_e_a_trava_some_com_o_processo(tmp_path):
    lock = tmp_path / "coletor.trava"
    with resources.single_run(lock):
        code = ("import sys; from pathlib import Path; from app.library.collector.resources import *\n"
                "try:\n  with single_run(Path(sys.argv[1])): print('entrou')\nexcept AlreadyRunning: print('ocupado')")
        result = subprocess.run([sys.executable, "-c", code, str(lock)], capture_output=True, text=True, timeout=60)
        assert result.stdout.strip() == "ocupado", result.stderr
    with resources.single_run(lock):
        pass


def test_migracao_do_coletor_sobe_desce_e_confere_com_os_modelos(library):  # noqa: F811
    from alembic import command

    from app.library import db

    path = library.folder / "catalogo.db"
    config = db.alembic_config(path)
    command.check(config)
    command.downgrade(config, "0001_catalogo")
    with sqlite3.connect(path) as connection:
        names = {r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert "works" in names and not any(n.startswith("coleta") or n == "mapa_assunto" for n in names)
    command.upgrade(config, "head")
    command.check(config)


def test_bloco_inteiro_que_dispara_junto_perde_o_pico():
    normal = {code: 500 for code in range(1, 400)}
    burst = {code: 24_000 + code % 7 for code in range(200, 260)}
    fixed = burst_corrections(normal | burst | {230: 60_000})
    assert set(fixed) == set(burst) and fixed[230] > 35_000 and fixed[231] < 10
    # Um sucesso isolado e clássicos vizinhos acima da média não mudam.
    assert burst_corrections(normal | {50: 90_000} | {code: 6_000 for code in range(300, 320)}) == {}
    assert burst_corrections({1: 5, 2: 90_000}) == {} and burst_corrections({}) == {}


@pytest.mark.parametrize("subjects,refused", [
    (subject("Erotic fiction"), True), (subject("Incest -- Fiction") + subject("Pornography"), True),
    ("<pgterms:bookshelf><rdf:Description><rdf:value>Category: Sexuality &amp; Erotica</rdf:value></rdf:Description></pgterms:bookshelf>", True),
    ("<pgterms:bookshelf><rdf:Description><rdf:value>Category: Gender &amp; Sexuality Studies</rdf:value></rdf:Description></pgterms:bookshelf>", False),
    (subject("Love stories"), False)])
def test_conteudo_adulto_nao_entra(subjects, refused):
    c = parse_record(rdf(subjects=subjects))
    assert bool(c.refusal) is refused and (candidate_rights(c, TODAY).status == LIVRE) is not refused
