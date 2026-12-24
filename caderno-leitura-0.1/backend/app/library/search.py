"""Busca FTS5, filtros independentes e contagens (spec 130 §4.2)."""
from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass, field, fields
from functools import lru_cache
from pathlib import Path

from sqlalchemy import Select, and_, func, literal_column, or_, select, text
from sqlalchemy.orm import Session, selectinload

from app.library.models import Contribution, Person, Term, TermLabel, Work, WorkTerm
from app.library.terms import preferred_label
from app.library.text import normalize

TERM_FACETS = ("categoria", "tema", "epoca", "lugar", "genero")
PAGE_SIZE = 24
FACET_LIMIT = 40
SORTS = ("relevancia", "recentes", "titulo", "ano")
MAX_QUERY_TOKENS = 12
TITLES_FILE = Path(__file__).resolve().parents[1] / "data" / "library_titles_pt.json"


@dataclass(frozen=True)
class Filters:
    q: str = ""
    categoria: tuple[str, ...] = ()
    tema: tuple[str, ...] = ()
    epoca: tuple[str, ...] = ()
    lugar: tuple[str, ...] = ()
    genero: tuple[str, ...] = ()
    lingua: tuple[str, ...] = ()
    autor: tuple[int, ...] = ()

    @property
    def is_empty(self) -> bool:
        return not any(getattr(self, f.name) for f in fields(self))


@dataclass
class FacetOption:
    value: str
    label: str
    count: int
    parent: str | None = None


@dataclass
class SearchResult:
    total: int
    works: list[Work]
    facets: dict[str, list[FacetOption]] = field(default_factory=dict)


# ---------------------------------------------------------------------------------------------------- índice

@lru_cache(maxsize=1)
def portuguese_titles() -> dict[tuple[str, str], tuple[str, ...]]:
    """Títulos em português de livros da fonte, por (fonte, código). Servem só à busca: a ficha não muda."""
    table: dict[tuple[str, str], tuple[str, ...]] = {}
    for section, entries in json.loads(TITLES_FILE.read_text(encoding="utf-8")).items():
        source = section.split("/")[0]
        for code, names in entries.items():
            table[source, code] = (*table.get((source, code), ()), *names)
    return table


def index_work(session: Session, work_id: int) -> None:
    """Regrava o livro no índice, na mesma transação. Só livros publicados entram."""
    session.flush()
    session.execute(text("DELETE FROM work_search WHERE rowid = :id"), {"id": work_id})
    work = session.scalar(select(Work).where(Work.id == work_id).execution_options(populate_existing=True))
    if work is None or work.status != "publicada":
        return
    people = session.execute(
        select(Person.name, Person.aliases).join(Contribution).where(Contribution.work_id == work_id)
    ).all()
    labels = session.scalars(
        select(TermLabel.normalized).join(WorkTerm, WorkTerm.term_id == TermLabel.term_id)
        .where(WorkTerm.work_id == work_id).distinct()
    )
    session.execute(
        text("INSERT INTO work_search(rowid, title, people, terms, extra) VALUES (:id, :title, :people, :terms, :extra)"),
        {
            "id": work_id,
            "title": normalize(" ".join((work.title, *portuguese_titles().get((work.source, work.source_id or ""), ())))),
            "people": normalize(" ".join(f"{name} {aliases}" for name, aliases in people)),
            "terms": " ".join(labels),
            "extra": normalize(f"{work.subtitle} {work.original_title}"),
        },
    )


def reindex_all(session: Session) -> int:
    session.execute(text("DELETE FROM work_search"))
    ids = list(session.scalars(select(Work.id).where(Work.status == "publicada")))
    for work_id in ids:
        index_work(session, work_id)
    return len(ids)


def match_expression(query: str) -> str | None:
    """Só palavras normalizadas entram na expressão, sempre entre aspas: não há como injetar sintaxe do FTS5."""
    tokens = normalize(query).split()[:MAX_QUERY_TOKENS]
    return " AND ".join(f'"{t}"*' for t in tokens) if tokens else None


# ---------------------------------------------------------------------------------------------------- filtros

def _term_condition(kind: str, slugs: Iterable[str]):
    return Work.id.in_(
        select(WorkTerm.work_id).join(Term, Term.id == WorkTerm.term_id)
        .where(WorkTerm.kind == kind, Term.kind == kind, Term.slug.in_(list(slugs)))
    )


def _conditions(filters: Filters, skip: str | None = None) -> list:
    conditions = [Work.status == "publicada"]
    if expression := match_expression(filters.q):
        conditions.append(Work.id.in_(
            select(literal_column("rowid")).select_from(text("work_search"))
            .where(text("work_search MATCH :match").bindparams(match=expression))
        ))
    elif filters.q.strip():
        conditions.append(Work.id == -1)  # só pontuação: nada encontrado
    for kind in TERM_FACETS:
        values = getattr(filters, kind)
        if not values:
            continue
        if kind == "tema":  # temas restringem: todos precisam estar no livro, inclusive na contagem do próprio filtro
            conditions.extend(_term_condition(kind, [slug]) for slug in values)
        elif kind != skip:
            conditions.append(_term_condition(kind, values))
    if filters.lingua and skip != "lingua":
        conditions.append(Work.language.in_(filters.lingua))
    if filters.autor and skip != "autor":
        conditions.append(Work.id.in_(
            select(Contribution.work_id).where(Contribution.role == "autor", Contribution.person_id.in_(filters.autor))
        ))
    return conditions


def _ordered(query: Select, filters: Filters, sort: str) -> Select:
    if sort == "relevancia" and (expression := match_expression(filters.q)):
        rank = (
            select(literal_column("rowid").label("work_id"),
                   literal_column("bm25(work_search, 10.0, 6.0, 8.0, 3.0)").label("score"))
            .select_from(text("work_search")).where(text("work_search MATCH :rank").bindparams(rank=expression))
            .subquery()
        )
        return query.join(rank, rank.c.work_id == Work.id).order_by(rank.c.score, Work.id)
    if sort == "titulo":
        return query.order_by(func.unaccent(Work.title), Work.id)
    if sort == "ano":
        return query.order_by(Work.year.is_(None), Work.year, Work.id)
    return query.order_by(Work.published_at.desc(), Work.id.desc())


def _base(filters: Filters, skip: str | None):
    """Livros que atendem aos filtros, calculados uma vez só por consulta (``MATERIALIZED``)."""
    return select(Work.id).where(and_(*_conditions(filters, skip=skip))).cte("base").prefix_with("MATERIALIZED")


# CROSS JOIN fixa a ordem no SQLite: parte dos livros já filtrados e procura pelo índice. Sem isso, o planejador
# às vezes varre a tabela inteira para cada livro e a conta leva segundos.
def term_counts(session: Session, filters: Filters, kinds: Iterable[str], skip: str | None = None) -> dict[int, int]:
    """Quantos livros do resultado têm cada termo dos tipos pedidos."""
    base, term_id = _base(filters, skip), literal_column("work_terms.term_id")
    return dict(session.execute(
        select(term_id, func.count()).select_from(text("base CROSS JOIN work_terms")).add_cte(base)
        .where(text("work_terms.work_id = base.id"), literal_column("work_terms.kind").in_(list(kinds)))
        .group_by(term_id)
    ).tuples().all())


def _facets(session: Session, filters: Filters) -> dict[str, list[FacetOption]]:
    """Contagens de todos os filtros. Os que não estão em uso têm a mesma base e saem de uma consulta só."""
    count = func.count().label("n")
    # Tema marcado também usa a base comum: ele restringe o próprio filtro.
    own = [k for k in TERM_FACETS if k != "tema" and getattr(filters, k)]
    shared = [k for k in TERM_FACETS if k not in own]
    counts = term_counts(session, filters, shared)
    for kind in own:
        counts |= term_counts(session, filters, [kind], skip=kind)
    facets = _term_options(session, counts)
    languages = session.execute(
        select(Work.language, count).where(*_conditions(filters, skip="lingua"))
        .group_by(Work.language).order_by(count.desc(), Work.language)
    )
    facets["lingua"] = [FacetOption(lang, lang, n) for lang, n in languages]
    base, person_id = _base(filters, "autor"), literal_column("work_people.person_id")
    top = (
        select(person_id.label("person_id"), count).select_from(text("base CROSS JOIN work_people")).add_cte(base)
        .where(text("work_people.work_id = base.id AND work_people.role = 'autor'")).group_by(person_id)
        .order_by(count.desc(), person_id).limit(FACET_LIMIT).subquery()
    )
    authors = session.execute(
        select(Person.id, Person.name, top.c.n).join(top, top.c.person_id == Person.id)
        .order_by(top.c.n.desc(), Person.normalized_name)
    )
    facets["autor"] = [FacetOption(str(pid), name, n) for pid, name, n in authors]
    return facets


def _term_options(session: Session, counts: dict[int, int]) -> dict[str, list[FacetOption]]:
    terms = {t.id: t for t in session.scalars(select(Term).options(selectinload(Term.labels)).where(Term.is_active))}
    facets: dict[str, list[FacetOption]] = {k: [] for k in TERM_FACETS}
    for term_id, count in sorted(counts.items(), key=lambda item: -item[1]):
        term = terms.get(term_id)
        if term is None or (term.kind in ("tema", "genero") and len(facets[term.kind]) >= FACET_LIMIT):
            continue
        parent = terms.get(term.parent_id)
        facets[term.kind].append(FacetOption(term.slug, preferred_label(term), count, parent.slug if parent else None))
    for options in facets.values():
        options.sort(key=lambda o: (-o.count, normalize(o.label)))
    return facets


def search(
    session: Session, filters: Filters, *, sort: str = "relevancia", page: int = 1, with_facets: bool = True
) -> SearchResult:
    conditions = _conditions(filters)
    total = session.scalar(select(func.count()).select_from(Work).where(*conditions)) or 0
    query = _ordered(select(Work).where(*conditions), filters, sort)
    works = list(session.scalars(
        query.options(selectinload(Work.contributions).selectinload(Contribution.person), selectinload(Work.files),
                      selectinload(Work.term_links).selectinload(WorkTerm.term))
        .offset((page - 1) * PAGE_SIZE).limit(PAGE_SIZE)
    ))
    result = SearchResult(total, works)
    if with_facets:
        result.facets = _facets(session, filters)
    return result


def has_results(session: Session, filters: Filters) -> bool:
    return session.scalar(select(Work.id).where(*_conditions(filters)).limit(1)) is not None


def published_counts(session: Session, term_ids: Iterable[int]) -> dict[int, int]:
    return dict(session.execute(
        select(WorkTerm.term_id, func.count()).join(Work, Work.id == WorkTerm.work_id)
        .where(Work.status == "publicada", WorkTerm.term_id.in_(list(term_ids))).group_by(WorkTerm.term_id)
    ).tuples().all())


def suggest_terms(session: Session, query: str, limit: int = 6) -> list[tuple[Term, int]]:
    """Termos cujo nome ou sinônimo, em qualquer língua, combina com a busca; exatos primeiro. Só com livros."""
    needle = normalize(query)
    if len(needle) < 2:
        return []
    rows = session.execute(
        select(TermLabel.term_id, TermLabel.normalized).join(Term)
        .where(Term.is_active, Term.merged_into_id.is_(None), Term.kind != "atalho",
               or_(TermLabel.normalized == needle, TermLabel.normalized.startswith(needle, autoescape=True),
                   TermLabel.normalized.contains(" " + needle, autoescape=True)))
        .limit(400)
    )
    best: dict[int, int] = {}
    for term_id, label in rows:
        rank = 0 if label == needle else 1 if label.startswith(needle) else 2
        best[term_id] = min(rank, best.get(term_id, 9))
    counts = published_counts(session, best)
    ids = sorted(counts, key=lambda i: (best[i], -counts[i]))[:limit]
    terms = {t.id: t for t in session.scalars(
        select(Term).options(selectinload(Term.labels)).where(Term.id.in_(ids))
    )}
    return [(terms[i], counts[i]) for i in ids]
