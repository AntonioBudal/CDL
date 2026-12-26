"""Coletor (spec 131), livro: extração segura, limpeza, mapa de assuntos e PDF. Só textos fictícios."""
from __future__ import annotations

import io
import json
import os
import re
import subprocess
import sys
import time
import zipfile
from datetime import date

import pytest

from app.library.collector import clean, render_pdf
from app.library.collector.clean import CleanBook, CleanError, clean_css, clean_package
from app.library.collector.subjects import MAP_FILE, Mapping, initial_map, translate
from app.library.terms import SEED_FILE
from tests.collector_support import TEXT, book_html, image_bytes, package

LONG = f"<p>{TEXT}</p>" * 4


def clean_it(tmp_path, html=None, files=None, roles=frozenset({"autor"}), **options) -> CleanBook:
    path = tmp_path / "p.zip"
    path.write_bytes(package(html, files, **options))
    folder = tmp_path / "livro"
    folder.mkdir(exist_ok=True)
    return clean_package(path, folder, set(roles))


# ------------------------------------------------------------------------------------------------ pacote

@pytest.mark.parametrize("name", ["../fora.html", "/raiz.html", "C:/x.html", "a/../../b.html", "..\\fora.html", "x:y.html"])
def test_caminho_perigoso_recusa_o_pacote(tmp_path, name):
    with pytest.raises(CleanError, match="perigoso"):
        clean_it(tmp_path, files={name: b"x"})
    assert not list(tmp_path.rglob("*.html")) and not list((tmp_path / "livro").iterdir())


def test_atalho_senha_bomba_e_pacote_sem_livro(tmp_path, monkeypatch):
    path = tmp_path / "p.zip"
    link = zipfile.ZipInfo("atalho.html")
    link.external_attr = 0o120777 << 16
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(link, "/etc/x")
    with pytest.raises(CleanError, match="perigoso"):
        clean_package(path, tmp_path, set())
    with pytest.raises(CleanError, match="expande"):
        clean_it(tmp_path, files={"b.bin": b"\0" * (11 * clean.MB)})
    with pytest.raises(CleanError, match="HTML"):
        clean_it(tmp_path, "", {"leia.txt": b"x"})
    monkeypatch.setattr(clean, "MAX_ENTRIES", 2)
    with pytest.raises(CleanError, match="demais"):
        clean_it(tmp_path, files={"a": b"1", "b": b"2"})
    path.write_bytes(b"PK\x03\x04 lixo")
    with pytest.raises(CleanError, match="corrompido"):
        clean_package(path, tmp_path, set())


# ------------------------------------------------------------------------------------------------ marca e texto

def test_sai_so_a_marca_e_o_texto_fica_igual(tmp_path):
    body = ("<h1>Livro de Teste</h1><p>Produced by Ana Fictícia and the Distributed Proofreaders for Project Gutenberg</p>"
            "<p>Vírgulas &lt;b&gt; &amp; “aspas” — e <i>itálico</i>,\n quebra.</p><pre>  verso\n    recuado</pre>" + LONG)
    book = clean_it(tmp_path, book_html(body))
    assert book.alerts == [] and "Gutenberg" not in book.body and "Proofreaders" not in book.body and "licença" not in book.body
    assert "Vírgulas &lt;b&gt; &amp; “aspas” — e <i>itálico</i>,\n quebra." in book.body
    assert "<pre>  verso\n    recuado</pre>" in book.body and book.body.count(TEXT) == 4
    assert book.removed_chars > 0
    assert CleanBook.load(tmp_path / "livro") == book


@pytest.mark.parametrize("extra", [
    "<p>Johannes Gutenberg inventou a prensa em Mainz.</p>",
    "<p>This book was produced by the printers of London.</p>",
])
def test_gutenberg_a_pessoa_e_creditos_do_autor_ficam(tmp_path, extra):
    book = clean_it(tmp_path, book_html(extra + LONG))
    assert extra in book.body and book.alerts == []


def test_na_duvida_nao_apaga_e_avisa(tmp_path):
    long_note = "<p>O autor fala do Project Gutenberg num parágrafo do livro.</p>"
    book = clean_it(tmp_path, book_html(long_note + LONG))
    assert long_note in book.body and any("Project Gutenberg" in a for a in book.alerts)
    book = clean_it(tmp_path, book_html(LONG, header="", footer=""))
    assert any("cabeçalho" in a for a in book.alerts)


def test_pacote_antigo_sem_blocos_marcados_usa_as_linhas_de_inicio_e_fim(tmp_path):
    header = "<p>The Project Gutenberg eBook</p><p>*** START OF THIS PROJECT GUTENBERG EBOOK X ***</p>"
    footer = "<p>*** END OF THIS PROJECT GUTENBERG EBOOK X ***</p><p>Project Gutenberg License</p>"
    book = clean_it(tmp_path, book_html(LONG, header=header, footer=footer, head="<style>p{color:#111}</style>"))
    assert book.alerts == [] and "Gutenberg" not in book.body and book.css == "p{color:#111}"


def test_curto_dividido_e_ilegivel_geram_alerta(tmp_path):
    assert any("curto" in a for a in clean_it(tmp_path, book_html("<p>oi</p>")).alerts)
    book = clean_it(tmp_path, book_html(LONG), {"parte2.html": b"<p>x</p>"})
    assert any("vários arquivos" in a for a in book.alerts)
    assert any("caracteres" in a for a in clean_it(tmp_path, book_html(LONG + "\ufffd" * 9)).alerts)


@pytest.mark.parametrize("line,role", [
    ("Translated from the French by J. Fictício", "tradutor"), ("Traduit de l'anglais par M. Fictif", "tradutor"),
    ("Traducção de F. Fictício", "tradutor"), ("Traduzido por F. Fictício", "tradutor"), ("Übersetzt von F. Fiktiv", "tradutor"),
    ("With an Introduction by F. Fictional", "prefaciador"), ("Illustrated by F. Fictional", "ilustrador"),
    ("Edited, with notes, by F. Fictional", "organizador"),
])
def test_pessoa_na_folha_de_rosto_que_a_ficha_nao_tem(tmp_path, line, role):
    html = book_html(f"<h1>Livro</h1><p>{line}</p>" + LONG)
    if role != "organizador":
        assert any("a ficha da fonte" in a for a in clean_it(tmp_path, html).alerts)
    assert clean_it(tmp_path, html, roles={"autor", role}).alerts == []


# ------------------------------------------------------------------------------------------------ conteúdo ativo

def test_nada_ativo_nem_externo_sobrevive(tmp_path):
    evil = ('<script>alert(1)</script><p onclick="x()" style="background:url(http://e.ex/a);color:red">oi</p>'
            '<iframe src="https://e.ex"></iframe><object data="x"><p>dentro</p></object><form action="https://e.ex"><input name="a">campo</form>'
            '<a href="https://e.ex/x">fora</a><a href="javascript:x()">js</a><a href="#cap" id="v">dentro</a><h2 id="cap">Cap</h2>'
            '<img src="https://e.ex/i.png" alt="externa"><img src="data:image/png;base64,AAAA"><svg><script>x</script></svg>'
            '<meta http-equiv="refresh" content="0;url=https://e.ex"><base href="https://e.ex"><video src="v.mp4"></video>')
    book = clean_it(tmp_path, book_html(evil + LONG, head='<link rel="stylesheet" href="https://e.ex/a.css">'))
    assert not re.search(r"script|onclick|iframe|<object|<form|<input|https?:|javascript|data:|<svg|<meta|<base|<video|url\(", book.body, re.I)
    assert '<a href="#cap"' in book.body or 'href="#cap"' in book.body
    assert "campo" in book.body and '<p style="color:red">oi</p>' in book.body and "fora" in book.body
    assert any("imagem" in a for a in book.alerts)


@pytest.mark.parametrize("css", [
    "@import 'https://e.ex/a.css'; p{color:red}", "p{background:url(https://e.ex/a)} i{color:red}",
    "p{background:URL( 'x' )} i{color:red}", "@font-face{font-family:x;src:url(a.woff)} i{color:red}",
])
def test_estilo_perde_o_que_carrega_de_fora_e_mantem_o_resto(css):
    result = clean_css(css)
    assert "color:red" in result and not re.search(r"url|import|font-face|e\.ex", result, re.I)


@pytest.mark.parametrize("css", [r"p{background:\75rl(https://e.ex/a)}", r"p{background:u\72 l(x)}", "p{width:expression(alert(1))}",
                                 "p{background:image-set('https://e.ex/a' 1x)}", "a{-moz-binding:x}"])
def test_estilo_disfarcado_e_descartado(css):
    assert clean_css(css) == ""


def test_estilo_nao_fecha_a_etiqueta():
    assert "<" not in clean_css("p{color:red}</style><script>x</script>")


def test_imagens_do_pacote_sao_conferidas_reduzidas_e_renomeadas(tmp_path):
    from PIL import Image

    files = {"images/a b.png": image_bytes(), "images/grande.jpg": image_bytes("JPEG", (4000, 2000)), "images/falsa.png": b"MZ nao e imagem"}
    body = '<img src="images/a b.png"><img src="images/grande.jpg"><img src="images/a b.png"><a href="images/grande.jpg">x</a>'
    book = clean_it(tmp_path, book_html(body + LONG), files)
    assert book.images == ["img0001.png", "img0002.jpg"] and book.alerts == [] and "grande" not in book.body
    assert Image.open(tmp_path / "livro" / "imagens" / "img0002.jpg").size == (1600, 800)
    book = clean_it(tmp_path, book_html('<img src="images/falsa.png"><img src="images/nada.png">' + LONG), files)
    assert book.images == [] and "Faltam 2 imagens do livro." in book.alerts
    assert book.missing == ["images/falsa.png", "images/nada.png"]


def test_capitulos_em_pagina_nova_so_quando_faz_sentido(tmp_path):
    novel = "<h1>Livro</h1><h1>de Teste</h1><p>Editora Fictícia, rua da Prensa, número 10, Lisboa, 1899</p>" + "".join(f"<h3>{i}</h3><h4>Título {i}</h4>{LONG}" for i in range(6))
    book = clean_it(tmp_path, book_html(novel))
    assert book.body.count("lt-capitulo") == 6  # os 6 capítulos; a folha de rosto já vem depois da capa
    assert book.headings[2][1:] == (3, "0") and not book.has_own_index
    poems = "<h1>Poemas</h1>" + "".join(f"<h3>Poema {i}</h3><p>verso fictício curto</p>" for i in range(200))
    assert "lt-capitulo" not in clean_it(tmp_path, book_html(poems)).body


# ------------------------------------------------------------------------------------------------ assuntos

MAP = Mapping(dict(initial_map()))


def test_mapa_inicial_so_usa_termos_que_existem():
    seed = {f"{t['kind']}:{t['id']}" for t in json.loads(SEED_FILE.read_text(encoding="utf-8")) if t["kind"] != "atalho"}
    data = json.loads(MAP_FILE.read_text(encoding="utf-8"))
    assert set(data) == {"lcc", "lcsh", "estante"}
    assert {t for entries in data.values() for terms in entries.values() for t in terms} <= seed
    assert sum(len(v) for v in data.values()) == len(initial_map())  # nenhum assunto repetido depois de normalizar


@pytest.mark.parametrize("subjects,expected,absent", [
    ([("lcsh", "Genealogy")], {"tema:genealogia"}, set()), ([("lcc", "CS")], {"tema:genealogia"}, set()),
    ([("lcsh", "Portugal -- History -- 19th century")], {"lugar:portugal", "categoria:historia", "epoca:seculo-xix"}, set()),
    ([("lcsh", "Portugal -- History -- 19th century -- Fiction"), ("lcc", "PQ")],
     {"lugar:portugal", "epoca:seculo-xix", "categoria:literatura"}, {"categoria:historia"}),
    ([("lcsh", "Great Britain -- History -- Charles II, 1660-1685")], {"lugar:reino-unido", "epoca:seculo-xvii"}, set()),
    ([("lcsh", "Shakespeare, William, 1564-1616")], set(), {"epoca:seculo-xvi"}),
    ([("lcsh", "Shakespeare, William, 1564-1616 -- History and criticism")], {"categoria:critica-literaria"}, {"epoca:seculo-xvi"}),
    ([("lcsh", "Sevilla (Spain) -- Description and travel")], {"lugar:espanha", "categoria:viagens"}, set()),
    ([("lcc", "F2501")], {"lugar:brasil"}, set()), ([("lcc", "PS3500")], {"categoria:literatura"}, set()),
    ([("lcc", "QB"), ("estante", "Category: Novels")], {"categoria:astronomia", "genero:romance"}, {"categoria:romance"}),
])
def test_traducao_de_assuntos(subjects, expected, absent):
    terms = set(translate(subjects, MAP)[0])
    assert expected <= terms and not absent & terms


def test_assunto_desconhecido_vai_para_a_fila_e_pessoa_com_datas_nao():
    unknown = translate([("lcsh", "Coisa Inexistente -- Portugal"), ("lcsh", "Fictícia, Ana, 1850-1908"), ("lcsh", "Antiga, 470 BC-399 BC"), ("lcsh", "Velho, -approximately 1540"),
                         ("lcsh", "Lenda (Fictitious character)"), ("lcsh", "Duvidoso, 1555?-1632"), ("lcsh", "Success")], MAP)[1]
    assert unknown == [("lcsh", "Coisa Inexistente")]


# ------------------------------------------------------------------------------------------------ PDF

IMPRINT = render_pdf.Imprint("Livro <de> Teste", "um subtítulo", "pt", "Ana Fictícia", ("Tradução: Beto Fictício",), "Fonte Fictícia",
                             "https://livros.exemplo/1", 1899, "Domínio público no Brasil.", date(2026, 12, 23))


def test_pagina_do_livro_tem_politica_sumario_e_escapa_a_ficha(tmp_path):
    book = clean_it(tmp_path)
    page = render_pdf.build_page(book, IMPRINT)
    assert "script-src 'none'" in page and "Livro &lt;de&gt; Teste" in page and "<de>" not in page
    assert page.count('href="#lt-t') == 4 and "Sumário" in page and "https://livros.exemplo/1" in page
    book.has_own_index = True
    assert "Sumário" not in render_pdf.build_page(book, IMPRINT)


def test_edge_travado_e_encerrado_sem_tocar_em_outros(tmp_path):
    book = clean_it(tmp_path)
    fake = tmp_path / ("edge.cmd" if os.name == "nt" else "edge.sh")
    fake.write_text(f'@"{sys.executable}" -c "import time; time.sleep(60)"\r\n' if os.name == "nt" else "#!/bin/sh\nsleep 60\n")
    fake.chmod(0o755)
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        start = time.monotonic()
        with pytest.raises(render_pdf.RenderError, match="passou de 1"):
            render_pdf.render(book, IMPRINT, tmp_path, edge=fake, timeout=1)
        assert time.monotonic() - start < 30 and other.poll() is None
    finally:
        other.kill()
    assert not list(tmp_path.glob("edge-*")) and not (tmp_path / "livro.pdf").exists()


def test_pouca_memoria_no_meio_encerra_so_o_edge_do_coletor(tmp_path):
    book = clean_it(tmp_path)
    fake = tmp_path / ("edge.cmd" if os.name == "nt" else "edge.sh")
    fake.write_text(f'@"{sys.executable}" -c "import time; time.sleep(60)"\r\n' if os.name == "nt" else "#!/bin/sh\nsleep 60\n")
    fake.chmod(0o755)
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    asked = []
    book.chars = 4_000_000
    try:
        start = time.monotonic()
        with pytest.raises(render_pdf.RenderError, match="memória"):
            # Um aperto passageiro não derruba a conversão; só o que continua.
            render_pdf.render(book, IMPRINT, tmp_path, edge=fake, roomy=lambda: asked.append(1) or len(asked) == 2)
        assert time.monotonic() - start < 40 and other.poll() is None
        assert len(asked) == 2 + render_pdf.TIGHT_SECONDS
    finally:
        other.kill()
    assert not list(tmp_path.glob("edge-*")) and not (tmp_path / "livro.pdf").exists()


def test_livro_comum_nao_para_por_memoria_que_outro_programa_usa(tmp_path):
    book = clean_it(tmp_path)
    fake = tmp_path / ("edge.cmd" if os.name == "nt" else "edge.sh")
    fake.write_text(f'@"{sys.executable}" -c "import time; time.sleep(60)"\r\n' if os.name == "nt" else "#!/bin/sh\nsleep 60\n")
    fake.chmod(0o755)
    with pytest.raises(render_pdf.RenderError, match="passou de"):
        render_pdf.render(book, IMPRINT, tmp_path, edge=fake, timeout=render_pdf.TIGHT_SECONDS + 2, roomy=lambda: False)


def test_tempo_e_memoria_acompanham_o_tamanho_do_livro(tmp_path):
    book = clean_it(tmp_path)
    assert render_pdf.time_limit(book) == render_pdf.TIMEOUT and render_pdf.memory_needed(book) < 700
    # Medidas de 2026-12-26 com os livros que falharam na primeira noite.
    book.body, book.chars = "x" * 7_231_115, 4_324_242
    assert 600 < render_pdf.time_limit(book) <= render_pdf.MAX_TIMEOUT
    assert 2656 <= render_pdf.memory_needed(book) < 3500
    book.body = '<a href="#n1">1</a>' * 95_126
    assert render_pdf.memory_needed(book) > 7000
    book.body = "x" * 60_000_000
    assert render_pdf.time_limit(book) == render_pdf.MAX_TIMEOUT


@pytest.mark.skipif(os.name != "nt", reason="o Edge só é usado no Windows")
def test_edge_de_verdade_gera_pdf_com_texto_e_sem_rodar_script(tmp_path):
    from pypdf import PdfReader

    try:
        render_pdf.find_edge()
    except render_pdf.RenderError:
        pytest.skip("Edge não instalado")
    book = clean_it(tmp_path)
    book.body += '<p id="x">SCRIPT PARADO ελληνικά русский</p><script>document.getElementById("x").textContent="RODOU"</script>'
    info = render_pdf.render(book, IMPRINT, tmp_path / "livro")
    text = " ".join(p.extract_text() for p in PdfReader(io.BytesIO((tmp_path / "livro" / "livro.pdf").read_bytes())).pages)
    assert info.pages >= 4 and info.warnings == () and "SCRIPT PARADO" in text and "RODOU" not in text and "русский" in text
    assert "Sobre este arquivo" in text and not render_pdf.too_short(info, book)
    assert render_pdf.layout_alerts(tmp_path / "livro" / "livro.pdf", book) == []


SPEECHES = "".join(f'<p class="fala">{name}. Uma resposta fictícia qualquer.</p>' for name in ("Padre", "Capocomico", "Figliastra", "Madre")) * 12


@pytest.mark.skipif(os.name != "nt", reason="o Edge só é usado no Windows")
def test_recuo_negativo_nao_corta_letra_e_largura_fixa_nao_encolhe(tmp_path, monkeypatch):
    """No piloto, "Padre" saiu "adre" e um livro com figura de 800 pontos saiu inteiro em letra miúda."""
    from pypdf import PdfReader

    try:
        render_pdf.find_edge()
    except render_pdf.RenderError:
        pytest.skip("Edge não instalado")
    pdf = tmp_path / "livro" / "livro.pdf"

    def make(body):
        book = clean_it(tmp_path, book_html(body + LONG, head="<style>p.fala{text-indent:-5%} body{margin-left:20%}</style>"))
        render_pdf.render(book, IMPRINT, tmp_path / "livro")
        return render_pdf.layout_alerts(pdf, book)

    wide = '<div style="width: 800px">largo</div>'
    assert make(wide + SPEECHES) == []
    text = "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(pdf.read_bytes())).pages)
    assert text.count("Padre") == text.count("Capocomico") == 12
    # Com o modelo antigo, a conferência automática precisa acusar cada defeito.
    old = render_pdf.STYLE.replace("margin:16mm 0 18mm", "margin:16mm 15mm 18mm").replace("padding-left:15mm;padding-right:15mm", "")
    monkeypatch.setattr(render_pdf, "STYLE", old.replace('[style*="width"]', ".nada").replace(":where(.lt-livro *)", ".nada"))
    assert make(wide) == ["O texto saiu encolhido: há algo mais largo do que a folha."]
    assert make(SPEECHES) == ["Há palavras cortadas no começo das linhas."]
    assert make("<p>" + "孤鴻海上來池潢不敢顧側見雙翠鳥巢在三珠樹，" * 60 + "</p>") == []


def test_credito_partido_em_dois_paragrafos_sai_inteiro(tmp_path):
    body = ("<p>Produced by Ana Fictícia and the Online Distributed</p>\n<p>Proofreading Team at http://www.pgdp.net (This file was "
            "produced from images)</p><p>Produced by hand, the cloth was fine.</p>")
    text = clean_it(tmp_path, book_html(body + LONG)).body
    assert "Online Distributed" not in text and "Proofreading" not in text and "the cloth was fine" in text


def test_primeiro_capitulo_nao_deixa_folha_em_branco(tmp_path):
    chapters = "".join(f"<h2>Capítulo {i}</h2>{LONG}" for i in range(1, 5))
    assert clean_it(tmp_path, book_html(chapters)).body.count("lt-capitulo") == 3
    assert clean_it(tmp_path, book_html("<p>Dedicatória.</p>" + chapters)).body.count("lt-capitulo") == 4


def test_estante_de_operas_nao_e_livro_sobre_opera():
    terms = set(translate([("lcc", "PG"), ("lcsh", "War stories"), ("estante", "Opera"), ("estante", "Category: Novels")], MAP)[0])
    assert "genero:romance" in terms and not terms & {"tema:opera", "categoria:musica"}
    play = [("lcsh", "Spanish drama"), ("estante", "Category: Historical Novels"), ("estante", "Category: Plays/Films/Dramas")]
    assert "genero:romance" not in translate(play, MAP)[0]
