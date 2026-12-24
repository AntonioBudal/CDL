"""Spec 134: capas clássicas. Só fichas fictícias e pastas temporárias."""
from __future__ import annotations

import io
import random

import pytest
from PIL import Image

from app.library import catalog
from app.library.catalog import PersonInput
from app.library.collector import render_pdf
from app.library.covers import draw, store
from app.library.covers.draw import CoverData, draw_cover, fit, font_for
from app.library.covers.ornaments import ORNAMENTS
from app.library.covers.palette import AREAS, PIGMENTS, SLATE, contrast, effective_year, palette
from app.library.models import Work
from tests.collector_support import lab  # noqa: F401
from tests.library_support import ADMIN, READER, library, library_template, make_pdf  # noqa: F401


def data(**changes) -> CoverData:
    return CoverData(**{"title": "Livro de Teste", "author": "Ana Fictícia", "area": "filosofia", "language": "pt",
                        "year": 1850, "pages": 200, **changes})


def test_colors_stay_in_the_ranges_with_contrast():
    source = random.Random(1)
    for n in range(1000):
        area = source.choice(list(AREAS))
        year = source.choice([-3000, -399, 0, 1499, 1500, 1950, 2300, source.randint(1500, 1950)])
        p = palette(area, year, f"Autor {n}", f"Título {n}")
        low, high = PIGMENTS[AREAS[area]]
        assert low <= p.tone.hue <= high and 0.20 <= p.tone.lightness <= 0.36
        assert p.tone.chroma == 0.012 if AREAS[area] == SLATE else 0.03 <= p.tone.chroma <= 0.08
        assert contrast(p.ivory, p.cloth) >= 7 and contrast(p.brass, p.cloth) >= 7
        assert (255, 255, 255) not in (p.ivory, p.brass)


def test_older_books_are_darker():
    old, new = (palette("historia", y, "Ana", "Livro").tone for y in (1550, 1900))
    assert old.lightness < new.lightness and old.chroma < new.chroma


@pytest.mark.parametrize(("dates", "expected"), [
    ((1899, 1839, 1908), 1899), ((None, 1839, 1908), 1879), ((None, 1800, 1825), 1825), ((None, None, 1908), 1888),
    ((None, 1850, None), 1890), ((None, None, None), 1800)])
def test_missing_year(dates, expected):
    assert effective_year(*dates) == expected


@pytest.mark.parametrize("area", AREAS)
@pytest.mark.parametrize("width", [240, 600])
def test_every_area_draws_the_same_image_twice(area, width):
    book = data(area=area, pages=2100, title="Título de teste com várias palavras")
    first = draw_cover(book, width)
    assert first.size == (width, width * 3 // 2) and first.tobytes() == draw_cover(book, width).tobytes()
    output = io.BytesIO()
    first.save(output, "WEBP", quality=store.QUALITY[width], method=4)
    assert output.tell() <= (25_000 if width == 240 else 120_000)


def test_areas_have_ornament_and_exist_in_the_vocabulary(library):
    assert set(ORNAMENTS) == set(AREAS)
    with library.session() as s:
        roots = {t.slug for t in s.query(catalog.Term).filter_by(kind="categoria", parent_id=None)}
    assert roots == set(AREAS)


@pytest.mark.parametrize("title", [
    "A", "Palavra " * 60, "Semespaço" * 30, "Ἀπολογία Σωκράτους", "Записки фиктивного автора", "虚构的书" * 20])
def test_text_never_leaves_the_plate(title):
    for scale in (1.2, 6):
        block = fit(title, draw.TITLE_SIZES, scale)
        assert block and 0 < len(block.lines) <= 6
        assert all(block.width(line, scale) <= draw.TEXT_WIDTH * scale for line in block.lines)


def test_scripts_without_font_get_no_squares():
    assert font_for("كتاب خيالي") is None and font_for("Livro \U0001f600") is None
    assert draw_cover(data(title="كتاب خيالي"), 240).size == (240, 360)
    assert draw.capitals("Πλάτων") == "ΠΛΑΤΩΝ" and draw.capitals("José") == "JOSÉ"


def test_cover_is_served_cached_and_follows_the_record(library):
    work = library.add(terms=("categoria:etica",), people=[PersonInput("Ana Fictícia", "autor", 1820, 1890)])
    card = library.client.get(f"/api/biblioteca/obras/{work}").json()
    assert library.client.get("/api/biblioteca/obras").json()["items"][0]["cover"] == card["cover"]
    for width in (240, 600):
        r = library.client.get(f"{card['cover']}-{width}.webp")
        assert r.status_code == 200 and r.headers["content-type"] == "image/webp"
        assert "immutable" in r.headers["cache-control"] and "set-cookie" not in r.headers
        assert Image.open(io.BytesIO(r.content)).size == (width, width * 3 // 2)
    with library.session() as s:
        found = catalog.get_work(s, work)
        info = store.cover_data(found)
        assert (info.area, info.year) == ("filosofia", 1860)
        found.title = "Outro Livro de Teste"
        s.commit()
    new = library.client.get(f"/api/biblioteca/obras/{work}").json()["cover"]
    assert new != card["cover"] and library.client.get(f"{card['cover']}-240.webp").status_code == 404
    assert library.client.get(f"{new}-240.webp").status_code == 200
    assert [p.name for p in store.covers_dir().iterdir()] == [f"{work}-{new.rsplit('/', 1)[1]}-240.webp"]
    assert store.covers_bytes() > 0 and not library.acervo_queries


@pytest.mark.parametrize("suffix", ["-9000.webp", "-240.png", ".webp"])
def test_unknown_sizes_are_refused(library, suffix):
    cover = library.client.get(f"/api/biblioteca/obras/{library.add()}").json()["cover"]
    assert library.client.get(cover + suffix).status_code in (404, 422)
    assert not store.covers_dir().exists()


def test_unpublished_cover_is_for_the_admin_only(library):
    work = library.add(publish_it=False)
    with library.session() as s:
        key = store.cover_url(catalog.get_work(s, work))
    assert library.client.get(f"{key}-240.webp").status_code == 404
    address = f"/api/admin/biblioteca/obras/{work}/capa"
    assert library.client.get(address, headers=ADMIN).status_code == 200
    assert library.client.get(address, headers=READER).status_code == 403
    assert library.client.get(address).status_code == 401


def test_failure_keeps_the_book_available(library, monkeypatch):
    work = library.add()
    monkeypatch.setattr(store, "draw_cover", lambda *_: 1 / 0)
    page = library.client.get(f"/api/biblioteca/obras/{work}")
    assert page.status_code == 200 and page.json()["file"]
    r = library.client.get(f"{page.json()['cover']}-240.webp")
    assert r.status_code == 503 and r.headers["cache-control"] == "no-store"
    assert not list(store.covers_dir().iterdir())


# ------------------------------------------------------------------------------------------------ PDF do coletor

def test_pdf_cover_keeps_pages_and_searchable_text(tmp_path):
    from pypdf import PdfReader

    from app.library.collector.render_pdf import add_cover

    source, target = tmp_path / "livro.pdf", tmp_path / "capa.pdf"
    source.write_bytes(text_pdf("Livro de Teste"))
    info = add_cover(source, data(), target)
    before, after = PdfReader(source), PdfReader(target)
    assert info.pages == len(before.pages) == 3 and info.warnings == ()
    assert "Livro de Teste" in after.pages[0].extract_text()
    assert after.pages[0].mediabox == before.pages[0].mediabox
    assert len(after.pages[0].images) == 1 and not after.pages[1].images
    assert target.read_bytes().startswith(source.read_bytes()) and target.stat().st_size - source.stat().st_size < 600_000


def text_pdf(text: str) -> bytes:
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(make_pdf(3))))
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
                             NameObject("/BaseFont"): NameObject("/Helvetica")})
    writer.pages[0][NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
    stream = DecodedStreamObject()
    stream.set_data(f"BT /F1 20 Tf 30 200 Td ({text}) Tj ET".encode())
    writer.pages[0][NameObject("/Contents")] = writer._add_object(stream)
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


def test_collected_book_has_the_same_cover_as_the_site(lab, monkeypatch):
    used = []
    original = render_pdf.draw_cover
    monkeypatch.setattr(render_pdf, "draw_cover", lambda info, width: used.append(info) or original(info, 240))
    lab.codes(1)
    with lab.library.session() as s:
        work = catalog.get_work(s, s.query(Work.id).scalar())
        assert used == [store.cover_data(work)] and used[0].area == "literatura" and used[0].pages
        content = next((lab.library.folder / "arquivos").rglob("*.pdf")).read_bytes()
    from pypdf import PdfReader
    assert len(PdfReader(io.BytesIO(content)).pages[0].images) == 1


def test_collected_book_survives_a_cover_failure(lab, monkeypatch):
    monkeypatch.setattr(render_pdf, "draw_cover", lambda *_: 1 / 0)
    lab.codes(1)
    with lab.library.session() as s:
        assert s.query(Work).count() == 1 and catalog.get_work(s, s.query(Work.id).scalar()).files[0].pages
