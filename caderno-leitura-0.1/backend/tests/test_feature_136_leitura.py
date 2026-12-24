"""Modo leitura (spec 136): texto em partes, com as mesmas palavras, seguro e só de livro publicado. Livros fictícios."""
from __future__ import annotations

import io
import json
import re
import zipfile

import pytest
from library_support import make_pdf
from PIL import Image

from app.library import reading
from app.library.book_style import declarations, parse_rules
from app.library.collector.clean import text_of
from app.library.models import LibraryFile, Work
from app.library.storage import used_bytes

pytest_plugins = ["library_support"]

SENTENCE = "Palavra fictícia de teste número {}. "


def words(html: str) -> str:
    return "".join(text_of(reading.parse(html)).split())


def make(body: str, css: str = "", headings=(), sizes=None) -> reading.ReadingBook:
    return reading.build(body, css, list(headings), 7, "a" * 16, sizes or {})


def paragraphs(count: int, start: int = 0) -> str:
    return "".join(f"<p>{SENTENCE.format(i) * 8}</p>\n" for i in range(start, start + count))


# ------------------------------------------------------------------------------------------------ divisão

def test_short_book_is_one_part_with_numbered_units():
    book = make("<h1 id='a'>Livro de Teste</h1><p>Um.</p><hr><p>Dois.</p>", headings=[("a", 1, "Livro de Teste")])
    assert len(book.parts) == 1 and book.units == 3
    assert re.findall(r'data-n="(\d+)"', book.parts[0]) == ["0", "1", "2"]
    assert book.toc == [{"title": "Livro de Teste", "depth": 0, "anchor": "t-a", "part": 0, "unit": 0}]


def test_long_book_is_cut_at_chapters_and_keeps_every_word():
    body = "".join(
        f'<div class="chapter"><a id="cap{c}"></a><h2 id="t{c}" class="lt-capitulo">Capítulo {c}</h2>{paragraphs(150, c * 1000)}</div>'
        for c in range(6))
    book = make(body, headings=[(f"t{c}", 2, f"Capítulo {c}") for c in range(6)])
    assert len(book.parts) == 6
    assert all(words(p).startswith(f"Capítulo{i}") for i, p in enumerate(book.parts))
    # A âncora vazia antes do título vai junto com o capítulo.
    assert all(f'id="t-cap{i}"' in p for i, p in enumerate(book.parts))
    assert "".join(words(p) for p in book.parts) == words(body)
    assert [t["part"] for t in book.toc] == list(range(6))
    assert [s[0] for s in book.starts] == [i * 151 for i in range(6)]


@pytest.mark.parametrize("wrap", ["{}", "<div><section>{}</section></div>", "<blockquote>{}</blockquote>"])
def test_book_without_chapters_is_cut_between_paragraphs(wrap):
    body = wrap.format(paragraphs(1500))
    book = make(body)
    assert len(book.parts) >= 3
    assert max(len(p.encode()) for p in book.parts) < 200_000
    assert "".join(words(p) for p in book.parts) == words(body)
    for part in book.parts:  # cada parte abre e fecha o que está em volta
        assert part.count("<div") == part.count("</div>") and part.count("<p") == part.count("</p>")


def test_play_made_of_loose_lines_is_split_at_blank_lines():
    stanza = "Verso de teste<br>\n" * 4 + "<br>\n"
    book = make(f"<div><h2>Ato</h2>{stanza * 900}</div>")
    assert book.units == 901
    assert words(f"<h2>Ato</h2>{stanza * 900}") == "".join(words(p) for p in book.parts)


def test_heading_is_never_left_at_the_end_of_a_part():
    size = reading.MAX_PART
    body = f"<p>{'a' * (size - 200)}</p><h3>Título</h3><p>{'b ' * 200}</p><h3>Outro</h3><p>{'c ' * 200}</p>"
    book = make(body)
    assert len(book.parts) == 2
    assert not re.search(r"</h3>\s*$", book.parts[0])


def test_unclosed_marks_do_not_break_the_reader():
    body = "<b>" * 5000 + "Texto" + "<p>Um<p>Dois" + "<div>" * 3000 + "fim"
    assert "".join(words(p) for p in make(body).parts) == words(body)


def test_long_chapter_with_nested_lists_and_ordered_numbers():
    items = "".join(f"<li>Item {i} {'x' * 200}</li>" for i in range(1500))
    book = make(f"<ul>{items}</ul><ol start='5'><li>cinco</li></ol>")
    assert len(book.parts) >= 2
    assert '<ol start="5"' in book.parts[-1]


def test_numbered_list_continues_in_the_next_part():
    book = make("<ol start='5'>" + "".join(f"<li>Item {i} {'x' * 200}</li>" for i in range(1500)) + "</ol>")
    first = int(re.search(r'data-n="(\d+)"', book.parts[1])[1])
    assert book.parts[1].startswith(f'<ol start="{first + 5}">')


# ------------------------------------------------------------------------------------------------ ligações e tabelas

def test_links_know_the_part_and_dead_links_lose_the_address():
    body = (f'<p><a href="#nota">1</a> <a href="#aqui">x</a> <a href="#nada">y</a></p><p id="aqui">Aqui</p>'
            f'{paragraphs(1200)}<p id="nota">Nota de teste</p>')
    first, last = (book := make(body)).parts[0], book.parts[-1]
    assert f'href="#t-nota" data-parte="{len(book.parts) - 1}"' in first
    assert 'href="#t-aqui">' in first and "nada" not in first
    assert 'id="t-nota"' in last


def test_text_that_looks_like_a_link_is_not_touched():
    body = '<p>Escreva href="#nada" e class="x" no arquivo &lt;a href="#nada"&gt;.</p>'
    part = make(body).parts[0]
    assert words(part) == words(body)


def test_wide_table_is_wrapped_and_rows_are_units():
    part = make("<table><caption>T</caption><tr><th>a</th><td>b</td></tr><tr><td colspan='2'>c</td></tr></table>").parts[0]
    assert part.startswith('<div class="lt-tab" tabindex="0"')
    assert part.count("data-n=") == 3 and 'colspan="2"' in part


# ------------------------------------------------------------------------------------------------ segurança

HOSTILE = """<p onclick="alert(1)" style="background:url(http://mau.test/x)" class="modal app">Oi</p><script>alert(2)</script>
<style>p{color:red}</style><iframe src="http://mau.test"></iframe><img src="http://mau.test/a.png" onerror="alert(3)" alt="Figura">
<img src="imagens/../../segredo.png"><a href="javascript:alert(4)">a</a><a href="http://mau.test">b</a><form action="/x"><input name="q">
<button>Enviar</button></form><svg onload="alert(5)"><circle/></svg><a id="app" name="x" href="#app">c</a><object data="x"></object>
<math><mi href="http://mau.test" xlink:href="javascript:1">x</mi></math><p id='"><script>alert(6)</script>'>d</p><base href="http://mau.test">"""


def test_hostile_markup_is_removed():
    part = make(HOSTILE, css="p{position:fixed} .modal{background:url(http://mau.test)}").parts[0]
    assert not re.search(r"<[^>]*(?:mau\.test|javascript:|\son\w+=|\sstyle=)", part)
    for tag in ("script", "style", "iframe", "form", "input", "button", "svg", "object", "base"):
        assert f"<{tag}" not in part
    assert "modal" not in part and 'id="app"' not in part and 'id="t-app"' in part
    assert "alert(6)" in part and "<script" not in part  # virou nome de âncora escapado
    assert re.findall(r'src="([^"]*)"', part) == []


def test_only_known_images_get_an_address_and_a_size():
    part = make('<p><img src="imagens/img0001.png" width="100"><img src="imagens/img0002.png"></p>',
                sizes={"img0001.png": (400, 200)}).parts[0]
    assert 'src="/api/biblioteca/obras/7/texto/imagens/img0001.png?v=aaaaaaaa" width="100" height="50"' in part
    assert "img0002" not in part


# ------------------------------------------------------------------------------------------------ estilo

CSS = """/* comentário */ @media print { .n { display: none } p { text-align: right } }
p { margin-top: 0; margin-bottom: 0; text-indent: 1em } .poem .line { margin-left: 4em; text-indent: -2em }
.c, .t { text-align: center } .sc { font-variant: small-caps } .pagenum { position: absolute; left: 92% }
.oculto { visibility: hidden } p.big { font-size: 150% } .q i { font-style: normal } .q { font-style: italic } a:hover { color: red }"""


@pytest.mark.parametrize("html, wanted", [
    ('<p class="c">x</p>', "lt-c lt-j lt-ri"), ('<p align="right">x</p>', "lt-d lt-j lt-ri"), ('<span class="sc">x</span>', "lt-sc"),
    ('<span class="pagenum">[12]</span>', "lt-pg"), ('<span class="pagenum">Um texto que não é número de página</span>', ""),
    ('<span class="oculto">x</span>', "lt-oculto"), ("<p>x</p>", "lt-j lt-ri"), ('<p class="big">x</p>', "lt-gr lt-j lt-ri"),
    ('<span class="n">x</span>', ""), ('<p style="font-weight: 700; margin: 1em 0">x</p>', "lt-b"),
    ('<div class="poem"><div class="line">x</div></div>', "lt-pd lt-m2"), ('<div class="line">x</div>', ""),
    ('<div class="q"><i>x</i></div>', "lt-n"),
])
def test_book_style_becomes_our_classes(html, wanted):
    part = make(html, css=CSS).parts[0]
    inner = re.findall(r"<(?:p|span|div|i)([^>]*)>(?=x|\[|Um)", part)[-1]
    found = re.search(r'class="([^"]*)"', inner)
    assert set((found[1] if found else "").split()) == set(wanted.split())


def test_css_parser_ignores_what_it_cannot_check():
    assert parse_rules("a:hover{margin-left:1em} .a + .b{margin-left:1em} body{margin-left:9em} @import 'x'; .c{color:red}") == []
    assert declarations("margin: 1em 2em 3em 4em") == {"margin-top": "1em", "margin-bottom": "3em", "margin-left": "4em"}
    assert declarations("margin: 1em 2em 3em")["margin-left"] == "2em"
    assert declarations("margin: 0 2em")["margin-left"] == "2em"
    assert declarations("quebrado; margin-left:; :x") == {}


# ------------------------------------------------------------------------------------------------ rotas

def png() -> bytes:
    output = io.BytesIO()
    Image.new("RGB", (40, 20), "white").save(output, "PNG")
    return output.getvalue()


def add_text(library, work_id: int, code: str = "101", body: str = "", css: str = "") -> None:
    body = body or f'<h1 id="a">Livro de Teste</h1><p>Olá <img src="imagens/img0001.png"></p>{paragraphs(1200)}'
    folder = library.folder / "html"
    folder.mkdir(exist_ok=True)
    with zipfile.ZipFile(folder / f"gutenberg-{code}.zip", "w") as archive:
        archive.writestr("limpo.json", json.dumps({"body": body, "css": css, "headings": [["a", 1, "Livro de Teste"]]}))
        archive.writestr("imagens/img0001.png", png())
    with library.session() as s:
        work = s.get(Work, work_id)
        work.source, work.source_id = "gutenberg", code
        for file in work.files:
            file.is_generated = True
        s.commit()


def test_index_parts_and_images_are_served(library):
    work_id = library.add()
    assert library.client.get(f"/api/biblioteca/obras/{work_id}").json()["has_text"] is False
    assert library.client.get(f"/api/biblioteca/obras/{work_id}/texto").status_code == 404
    add_text(library, work_id)
    assert library.client.get(f"/api/biblioteca/obras/{work_id}").json()["has_text"] is True
    answer = library.client.get(f"/api/biblioteca/obras/{work_id}/texto")
    index = answer.json()
    assert "noindex" in answer.headers["x-robots-tag"] and "private" in answer.headers["cache-control"]
    assert len(index["parts"]) >= 2 and index["toc"][0]["title"] == "Livro de Teste"
    html = "".join(library.client.get(f"/api/biblioteca/obras/{work_id}/texto/{i}").json()["html"] for i in range(len(index["parts"])))
    assert html.count("data-n=") == index["units"]
    image = library.client.get(re.search(r'src="([^"]+)"', html)[1])
    assert image.status_code == 200 and image.headers["content-type"] == "image/png" and image.headers["x-content-type-options"] == "nosniff"
    assert library.client.get(f"/api/biblioteca/obras/{work_id}/texto/{len(index['parts'])}").status_code == 404
    for name in ("limpo.json", "img0009.png", "..%2Flimpo.json", "img0001.svg"):
        assert library.client.get(f"/api/biblioteca/obras/{work_id}/texto/imagens/{name}").status_code == 404
    assert "set-cookie" not in answer.headers and not library.acervo_queries


def test_prepared_text_counts_as_space_and_is_redone_when_the_package_changes(library):
    work_id = library.add()
    add_text(library, work_id)
    with library.session() as s:
        before = used_bytes(s)
        first = reading.prepared_file(s.get(Work, work_id))
        assert used_bytes(s) == before + first.stat().st_size
        assert reading.prepared_file(s.get(Work, work_id)) == first
    add_text(library, work_id, body="<p>Outro texto de teste</p>")
    with library.session() as s:
        second = reading.prepared_file(s.get(Work, work_id))
    assert second != first and not first.exists()


def test_withdrawn_book_disappears_at_once(library):
    work_id = library.add()
    add_text(library, work_id)
    assert library.client.get(f"/api/biblioteca/obras/{work_id}/texto/0").status_code == 200
    with library.session() as s:
        s.get(Work, work_id).status = "retirada"
        s.commit()
    for path in ("", "/0", "/imagens/img0001.png"):
        assert library.client.get(f"/api/biblioteca/obras/{work_id}/texto{path}").status_code == 404


def test_pdf_sent_by_hand_has_no_text(library):
    work_id = library.add()
    add_text(library, work_id)
    with library.session() as s:
        for file in s.query(LibraryFile).all():
            file.is_generated = False
        s.commit()
    assert library.client.get(f"/api/biblioteca/obras/{work_id}").json()["has_text"] is False
    assert library.client.get(f"/api/biblioteca/obras/{work_id}/texto").status_code == 404


def test_text_and_pdf_count_as_one_book_in_the_hourly_limit(library, monkeypatch):
    monkeypatch.setattr("app.library.delivery.get_library_hourly_books", lambda: 1)
    first, second = library.add("Livro Um"), library.add("Livro Dois", pdf=make_pdf(seed="dois"))
    add_text(library, first, "101")
    add_text(library, second, "102")
    url = library.client.get(f"/api/biblioteca/obras/{first}").json()["file"]["url"]
    assert library.client.get(url).status_code == 200
    assert library.client.get(f"/api/biblioteca/obras/{first}/texto").status_code == 200
    blocked = library.client.get(f"/api/biblioteca/obras/{second}/texto")
    assert blocked.status_code == 429 and int(blocked.headers["retry-after"]) > 0


def test_broken_package_answers_503_without_details(library):
    work_id = library.add()
    add_text(library, work_id)
    (library.folder / "html" / "gutenberg-101.zip").write_bytes(b"quebrado")
    answer = library.client.get(f"/api/biblioteca/obras/{work_id}/texto")
    assert answer.status_code == 503 and "zip" not in answer.text.lower()


@pytest.mark.parametrize("source, code", [("..", "x"), ("gutenberg", "../segredo"), ("gutenberg", "a/b"), ("gutenberg", "")])
def test_package_name_cannot_leave_the_folder(library, source, code):
    work_id = library.add()
    with library.session() as s:
        work = s.get(Work, work_id)
        work.source, work.source_id = source, code
        for file in work.files:
            file.is_generated = True
        assert reading.package_path(work) is None
