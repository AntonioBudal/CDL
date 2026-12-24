"""Fonte falsa para os testes do coletor (spec 131): livros, catálogo e rede fictícios."""
from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from PIL import Image

from app.library.catalog import PersonInput
from app.library.collector import http
from app.library.collector.connector import Candidate, Limits
from app.library.collector.pipeline import Collector
from app.library.collector.settings import CollectorSettings, get_settings, save_settings
from app.library.pdf_check import check_pdf
from tests.library_support import LibraryHarness, library, library_template, make_pdf  # noqa: F401

HOST = "livros.exemplo"
HEADER = ('<header class="pg-boilerplate pgheader" id="pg-header"><h2>The Project Gutenberg eBook of X</h2><div>licença '
          '<div>aninhada</div></div><div>*** START OF THE PROJECT GUTENBERG EBOOK X ***</div></header>')
FOOTER = ('<footer class="pg-boilerplate" id="pg-footer"><div>*** END OF THE PROJECT GUTENBERG EBOOK X ***</div>'
          "<p>Project Gutenberg License</p></footer>")
TEXT = "Era uma vez um livro fictício, com ação e coração. " * 12


def image_bytes(kind="PNG", size=(8, 8)) -> bytes:
    output = io.BytesIO()
    Image.new("RGB", size, "red").save(output, kind)
    return output.getvalue()


def book_html(body: str | None = None, *, head="", header=HEADER, footer=FOOTER) -> str:
    body = body if body is not None else "".join(f"<h2>Capítulo {i}</h2><p>{TEXT}</p><p>{TEXT}</p>" for i in range(1, 5))
    return f'<!DOCTYPE html><html><head><title>t</title>{head}</head><body>{header}{body}{footer}</body></html>'


def package(html: str | None = None, files: dict[str, bytes] | None = None, name="pg1-images.html") -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        if html != "":
            archive.writestr(name, html or book_html())
        for path, data in (files or {}).items():
            archive.writestr(path, data)
    return output.getvalue()


def candidate(code: int, language="pt", *, death=1908, subjects=None, downloads=None, people=None, title=None, **extra) -> Candidate:
    return Candidate(
        source="falsa", code=str(code), title=title or f"Livro de Teste {code}", language=language,
        people=people if people is not None else [PersonInput(f"Ana Fictícia {code}", "autor", 1850, death)],
        subjects=subjects or [("lcc", "PQ"), ("lcsh", "Love stories")], file_url=f"https://{HOST}/{code}.zip",
        downloads=downloads if downloads is not None else 10_000 - code, page_url=f"https://{HOST}/livro/{code}", **extra)


class FakeConnector:
    source, name = "falsa", "Fonte Fictícia"
    limits = Limits(hosts=frozenset({HOST}), pause_seconds=5)
    catalog_url = f"https://{HOST}/catalogo"

    def __init__(self, books: list[Candidate]) -> None:
        self.books = books

    def list_candidates(self, catalog: Path):
        assert catalog.is_file()
        yield from self.books


@dataclass
class Lab:
    library: LibraryHarness
    books: list[Candidate]
    now: datetime = datetime(2026, 12, 22, 6, 0, tzinfo=UTC)  # terça-feira, madrugada no Brasil
    requests: list[str] = field(default_factory=list)
    rendered: list[str] = field(default_factory=list)
    answers: dict[str, object] = field(default_factory=dict)
    fail: object = None

    def handler(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path.strip("/")
        self.requests.append(path)
        answer = self.answers.get(path, package() if path != "catalogo" else b"catalogo")
        if isinstance(answer, list):
            answer = answer.pop(0) if len(answer) > 1 else answer[0]
        return answer() if callable(answer) else httpx.Response(200, content=answer)

    def render(self, book, imprint, folder):
        if self.fail:
            self.fail("render")
        self.rendered.append(imprint.title)
        (folder / "livro.pdf").write_bytes(make_pdf(max(2, book.chars // 2000), seed=imprint.title))
        return check_pdf(folder / "livro.pdf")

    def collector(self, session, **options) -> Collector:
        fetcher = http.Fetcher(FakeConnector.limits, transport=httpx.MockTransport(self.handler), sleep=lambda s: None)
        options = {"render": self.render, "now": lambda: self.now, "sleep": lambda s: None, "memory": lambda mb: True} | options
        return Collector(session, FakeConnector(self.books), fetcher=fetcher, **options)

    def configure(self, **values) -> None:
        with self.library.session() as s:
            save_settings(s, CollectorSettings(**{**get_settings(s).model_dump(), **values}))
            s.commit()

    def week(self, *, scheduled=False, **options) -> Collector:
        with self.library.session() as s:
            c = self.collector(s, **options)
            c.run_week(scheduled=scheduled)
            return c

    def codes(self, *codes, **options) -> Collector:
        with self.library.session() as s:
            c = self.collector(s, **options)
            c.run_codes([str(x) for x in codes])
            return c

    def later(self, **delta) -> None:
        self.now += timedelta(**delta)


@pytest.fixture
def lab(library):  # noqa: F811
    lab = Lab(library, [candidate(i) for i in range(1, 6)])
    lab.configure(weekly_enabled=True, auto_publish=True, start_hour=0, end_hour=24, review_quota=0)
    return lab
