"""Apoio aos testes da biblioteca (spec 130): banco, pasta e PDFs fictícios em tmp_path."""
from __future__ import annotations

import io
import shutil
from dataclasses import dataclass
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import DEFAULT_OWNER_ID, DEFAULT_OWNER_USERNAME
from app.db.base import Base
from app.db.session import get_session
from app.library import db as library_db
from app.library.catalog import PersonInput, WorkInput, attach_pdf, create_work, publish
from app.library.delivery import limiter
from app.library.models import Term
from app.library.pdf_check import check_pdf
from app.library.storage import get_store, receive
from app.library.terms import sync_seed
from app.main import create_app
from app.models.user import User
from app.routers import library_public

READER_ID = "22222222-2222-2222-2222-222222222222"
ADMIN = {"X-User-Id": DEFAULT_OWNER_ID}
READER = {"X-User-Id": READER_ID}
INDEX = """<!doctype html><html lang="pt-BR"><head><title>Padrão</title>
<meta name="description" content="Padrão" /><link rel="canonical" href="https://leitorum.com" />
<meta property="og:title" content="Padrão" /><meta property="og:description" content="Padrão" />
<meta property="og:url" content="x" /><meta property="og:type" content="website" />
<meta name="twitter:title" content="x" /><meta name="twitter:description" content="x" />
<script id="schema-json-ld" type="application/ld+json">{"a": 1}</script></head>
<body><div id="app"><main><h1>Padrão</h1><div>x</div></main></div><script type="module" src="/a.js"></script></body></html>"""


def make_pdf(pages: int = 3, seed: str = "a", *, javascript: bool = False, password: str = "") -> bytes:
    from pypdf import PdfWriter
    from pypdf.actions import JavaScript

    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=300, height=400)
    writer.add_metadata({"/Title": f"PDF de Teste {seed}"})
    if javascript:
        writer.add_open_action(JavaScript("app.alert('x')"))
    if password:
        writer.encrypt(password, algorithm="RC4-128")
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


@dataclass
class LibraryHarness:
    client: TestClient
    folder: Path
    acervo: Path
    acervo_queries: list[str]

    def session(self) -> Session:
        return Session(library_db.get_library_engine(), expire_on_commit=False)

    def term(self, session: Session, kind: str, slug: str) -> int:
        return session.scalars(select(Term.id).where(Term.kind == kind, Term.slug == slug)).one()

    def add(self, title="Livro de Teste", terms=("categoria:romance",), *, author="Ana Fictícia", death=1900,
            language="pt", publish_it=True, pdf: bytes | None = None, **extra) -> int:
        """Cria (e publica) um livro direto no serviço; ``terms`` no formato ``tipo:slug``."""
        with self.session() as s:
            ids = [self.term(s, *t.split(":")) for t in terms]
            people = extra.pop("people", [PersonInput(author, "autor", death_year=death)])
            work = create_work(s, WorkInput(title=title, language=language, people=people, term_ids=ids, **extra))
            with receive(s, [pdf or make_pdf(seed=f"{title}{language}")]) as incoming:
                attach_pdf(s, work, incoming, check_pdf(incoming.path), get_store())
                if publish_it:
                    publish(s, work)
                s.commit()
            return work.id


def _build_templates(folder: Path) -> None:
    """Um catálogo migrado e semeado e um acervo com dois usuários, copiados por teste (migrar a cada um é lento)."""
    library_db.reset_library_engines()
    library_db.ensure_catalog()
    engine = library_db.get_library_engine()
    with Session(engine) as s:
        sync_seed(s)
        s.commit()
    with engine.connect() as connection:
        connection.exec_driver_sql("PRAGMA wal_checkpoint(TRUNCATE)")
    engine.dispose()
    library_db.reset_library_engines()
    acervo = create_engine(f"sqlite:///{(folder / 'acervo.db').as_posix()}")
    Base.metadata.create_all(acervo)
    with Session(acervo) as s:
        s.add_all([
            User(id=DEFAULT_OWNER_ID, username=DEFAULT_OWNER_USERNAME, display_name="Dono", role="admin", status="ativo"),
            User(id=READER_ID, username="leitor", display_name="Leitor", role="user", status="ativo"),
        ])
        s.commit()
    acervo.dispose()


@pytest.fixture(scope="session")
def library_template(tmp_path_factory):
    folder = tmp_path_factory.mktemp("modelo-biblioteca")
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("LEITORUM_LIBRARY", "on")
        patch.setenv("LEITORUM_LIBRARY_DIR", str(folder))
        _build_templates(folder)
    return folder


@pytest.fixture
def library(tmp_path, monkeypatch, library_template):
    folder, acervo, dist = tmp_path / "biblioteca", tmp_path / "caderno-de-teste.db", tmp_path / "dist"
    dist.mkdir()
    folder.mkdir()
    shutil.copy2(library_template / "catalogo.db", folder / "catalogo.db")
    shutil.copy2(library_template / "acervo.db", acervo)
    (dist / "index.html").write_text(INDEX, encoding="utf-8")
    monkeypatch.setenv("LEITORUM_LIBRARY", "on")
    monkeypatch.setenv("LEITORUM_LIBRARY_DIR", str(folder))
    monkeypatch.setenv("LEITORUM_STORAGE_FREE_MARGIN_BYTES", "0")
    monkeypatch.setenv("REQUIRE_AUTH", "true")
    library_db.reset_library_engines()
    engine = create_engine(f"sqlite:///{acervo.as_posix()}", connect_args={"check_same_thread": False})
    factory = sessionmaker(engine, autoflush=False)
    acervo_queries: list[str] = []
    event.listen(engine, "before_cursor_execute", lambda *args: acervo_queries.append(args[2]))

    def sessions():
        with factory() as s:
            yield s

    app = create_app(frontend_dist=dist)
    app.dependency_overrides[get_session] = sessions
    for item in (limiter, library_public.request_limiter, library_public.search_limiter):
        item.reset()
    yield LibraryHarness(TestClient(app), folder, acervo, acervo_queries)
    try:
        library_db.get_library_engine().dispose()
    except library_db.LibraryUnavailable:
        pass  # alguns testes tiram o catálogo de propósito
    library_db.reset_library_engines()
    engine.dispose()
