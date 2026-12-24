"""Copia um livro da biblioteca pública para o acervo de quem está logado (spec 137)."""
from __future__ import annotations

import logging
import threading
import unicodedata

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.library import catalog
from app.library.covers.store import cover_file
from app.library.models import Work
from app.models.book import Book
from app.services.canonical_categories import CANONICAL_INDEX_BY_SLUG
from app.services.category_service import assign_book_categories, get_or_create_canonical_category
from app.services.cover_service import process_and_save_cover
from app.services.in_common_service import first_author_surname_key
from app.services.media_quota import QuotaExceeded
from app.services.media_service import VaultLocked
from app.services.persistence import commit_changes

logger = logging.getLogger(__name__)
_lock = threading.Lock()  # servidor de processo único: dois cliques não criam dois livros

# Área da biblioteca -> categorias dos estudos. Vazio: não há equivalente claro, e a pessoa escolhe.
STUDY_CATEGORIES: dict[str, tuple[str, ...]] = {
    "literatura": ("literatura",), "romance": ("ficcao",), "contos-cronicas": ("ficcao",), "poesia": ("poesia",),
    "teatro": ("teatro",), "critica-literaria": ("critica",), "cartas-diarios": ("biografia",),
    "folclore-contos-populares": ("literatura",), "literatura-infantil": ("literatura",),
    "linguas": ("linguistica",), "linguistica": ("linguistica",), "gramatica": ("linguistica",),
    "dicionarios": ("linguistica",), "ensino-linguas": ("linguistica",), "retorica-escrita": ("linguistica",),
    "filosofia": ("filosofia",), "etica": ("filosofia",), "logica": ("filosofia",), "metafisica": ("filosofia",),
    "teoria-conhecimento": ("filosofia",), "estetica": ("filosofia",), "filosofia-politica": ("filosofia", "politica"),
    "filosofia-geral": ("filosofia",),
    "historia": ("historia",), "historia-geral": ("historia",), "historia-regional": ("historia",),
    "historia-local": ("historia",), "genealogia-familia": ("historia",), "historia-militar": ("historia",),
    "arqueologia": ("historia",), "historiografia": ("historia",), "biografias": ("biografia",),
    "sociedade": ("sociologia",), "sociologia": ("sociologia",), "antropologia": ("antropologia",),
    "politica": ("politica",), "economia": ("economia",), "direito": ("direito",), "educacao": ("educacao",),
    "costumes": ("antropologia",), "jornalismo": (),
    "psicologia": ("psicologia",), "psicologia-geral": ("psicologia",), "psicanalise": ("psicologia",),
    "religiao": ("religiao",), "cristianismo": ("religiao",), "judaismo": ("religiao",), "islamismo": ("religiao",),
    "religioes-orientais": ("religiao",), "mitologia": ("religiao",), "esoterismo": ("religiao",),
    "historia-religioes": ("religiao", "historia"),
    "ciencias": ("ciencia",), "matematica": ("ciencia",), "fisica": ("ciencia",), "quimica": ("ciencia",),
    "astronomia": ("ciencia",), "geologia": ("ciencia",), "biologia": ("ciencia",), "botanica": ("ciencia",),
    "zoologia": ("ciencia",), "historia-ciencia": ("ciencia", "historia"),
    "saude": ("medicina",), "medicina": ("medicina",), "enfermagem-cuidados": ("medicina",), "higiene": ("medicina",),
    "farmacia": ("medicina",),
    "tecnica": ("tecnologia",), "engenharia": ("tecnologia",), "agricultura": (), "culinaria": (), "artes-manuais": (),
    "computacao": ("tecnologia",), "navegacao-transportes": ("tecnologia",),
    "artes": ("arte",), "artes-visuais": ("arte",), "arquitetura": ("arte",), "musica": ("musica",),
    "fotografia-cinema": ("arte",), "jogos-esportes": (),
    "geografia-viagens": (), "geografia": (), "viagens": (), "cartografia": (),
    "referencia": (), "enciclopedias": (), "bibliografia": (), "periodicos": (),
}


def _key(text: str | None) -> str:
    """Só letras e números, sem acento, em qualquer escrita. A chave comum do acervo só conhece o alfabeto latino."""
    folded = unicodedata.normalize("NFKD", text or "").casefold()
    return "".join(c for c in folded if c.isalnum())


def study_author(work: Work) -> str:
    """Autores separados por ponto e vírgula: no acervo, vírgula quer dizer "Sobrenome, Nome"."""
    people = catalog.people_by_role(work, "autor") or catalog.people_by_role(work, "organizador")
    return "; ".join(p.name for p in people)


def _same_author(a: str | None, b: str | None) -> bool:
    if not _key(a) or not _key(b) or _key(a) == _key(b):
        return True
    surname = first_author_surname_key(a)
    return bool(surname) and surname == first_author_surname_key(b)


def find_in_studies(session: Session, user_id: str, work: Work) -> int | None:
    """Livro da pessoa com o mesmo título e autor. O da lixeira não conta."""
    title, author = _key(work.title), study_author(work)
    rows = session.execute(
        select(Book.id, Book.title, Book.author).where(Book.user_id == user_id, Book.deleted_at.is_(None)).order_by(Book.id))
    return next((r.id for r in rows if _key(r.title) == title and _same_author(author, r.author)), None)


def study_categories(work: Work) -> list[str]:
    slugs = (s for link in work.term_links if link.is_direct and link.kind == "categoria"
             for s in STUDY_CATEGORIES.get(link.term.slug, ()))
    return list(dict.fromkeys(slugs))


def _copy_cover(session: Session, book: Book, work: Work) -> bool:
    path = cover_file(work, 600)
    if path is None:
        return False
    try:
        book.cover_image = process_and_save_cover(path.read_bytes(), session=session, user_id=book.user_id, book_id=book.id)
        return True
    except (QuotaExceeded, VaultLocked, OSError) as error:
        logger.warning("Capa da obra %s não copiada: %s", work.id, type(error).__name__)
        return False


def take_to_studies(session: Session, user_id: str, work: Work) -> tuple[int, bool, bool]:
    """Devolve ``(livro, criado agora, capa copiada)``."""
    with _lock:
        existing = find_in_studies(session, user_id, work)
        if existing is not None:
            return existing, False, True
        slugs = study_categories(work)
        for slug in slugs:
            get_or_create_canonical_category(session, CANONICAL_INDEX_BY_SLUG[slug].name, category_id=slug)
        session.flush()
        book = Book(
            user_id=user_id, title=work.title, subtitle=work.subtitle or "", author=study_author(work) or None,
            year=work.year if work.year and 1000 <= work.year <= 2100 else None,
        )
        assign_book_categories(session, book, slugs)
        session.add(book)
        session.flush()
        cover = _copy_cover(session, book, work)
        commit_changes(session)
        return book.id, True, cover
