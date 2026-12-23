"""Vocabulário controlado: árvore curta de categorias, temas com sinônimos, época, lugar, gênero e atalhos (spec 130 §4)."""
from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session, selectinload

from app.library.models import TERM_KINDS, Term, TermLabel, TermRelation, Work, WorkTerm
from app.library.text import normalize, slugify

SEED_FILE = Path(__file__).resolve().parents[1] / "data" / "library_terms.json"
HIERARCHICAL = {"categoria", "epoca", "lugar"}
MAX_DEPTH = {"categoria": 2, "epoca": 3, "lugar": 4}


class TermError(ValueError):
    """Edição de termo recusada; a mensagem é mostrada ao administrador."""


def preferred_label(term: Term, lang: str = "pt") -> str:
    fallback = ""
    for label in term.labels:
        if label.is_preferred and label.lang == lang:
            return label.label
        if label.is_preferred and (not fallback or label.lang == "pt"):
            fallback = label.label
    return fallback or term.slug


def find_term(session: Session, kind: str, slug: str) -> Term | None:
    return session.scalar(
        select(Term).options(selectinload(Term.labels)).where(Term.kind == kind, Term.slug == slug)
    )


def resolve(session: Session, term: Term) -> Term:
    """Segue a junção até o termo que ficou."""
    seen = set()
    while term.merged_into_id is not None and term.id not in seen:
        seen.add(term.id)
        target = session.get(Term, term.merged_into_id)
        if target is None:
            break
        term = target
    return term


def ancestors(session: Session, term: Term) -> list[Term]:
    result, seen = [], {term.id}
    while term.parent_id is not None and term.parent_id not in seen:
        parent = session.get(Term, term.parent_id)
        if parent is None:
            break
        seen.add(parent.id)
        result.append(parent)
        term = parent
    return result


def _conflict(session: Session, kind: str, normalized: Iterable[str], ignore: int | None = None) -> str | None:
    query = (
        select(TermLabel.label).join(Term)
        .where(Term.kind == kind, Term.merged_into_id.is_(None), TermLabel.normalized.in_(list(normalized)))
    )
    if ignore is not None:
        query = query.where(Term.id != ignore)
    return session.scalar(query.limit(1))


def _free_slug(session: Session, kind: str, base: str) -> str:
    slug, n = base, 2
    while session.scalar(select(Term.id).where(Term.kind == kind, Term.slug == slug)) is not None:
        slug, n = f"{base}-{n}", n + 1
    return slug


def _labels(entries: Iterable[tuple[str, str, bool]]) -> list[TermLabel]:
    result, seen = [], set()
    for lang, label, is_preferred in entries:
        label = " ".join(label.split())
        key = (lang, normalize(label))
        if not key[1] or key in seen:
            continue
        seen.add(key)
        result.append(TermLabel(lang=lang, label=label, normalized=key[1], is_preferred=is_preferred))
    return result


def _check_parent(session: Session, kind: str, parent_id: int | None, term_id: int | None = None) -> None:
    if parent_id is None:
        return
    if kind not in HIERARCHICAL:
        raise TermError("Este tipo de termo não tem termo pai.")
    parent = session.get(Term, parent_id)
    if parent is None or parent.kind != kind or parent.merged_into_id is not None:
        raise TermError("O termo pai não existe ou é de outro tipo.")
    chain = [parent, *ancestors(session, parent)]
    if term_id is not None and term_id in {t.id for t in chain}:
        raise TermError("Um termo não pode ficar dentro dele mesmo.")
    if len(chain) >= MAX_DEPTH[kind]:
        raise TermError("A árvore já está no nível máximo.")


def create_term(
    session: Session, *, kind: str, names: dict[str, str], synonyms: dict[str, list[str]] | None = None,
    parent_id: int | None = None, related_ids: Iterable[int] = (),
) -> Term:
    if kind not in TERM_KINDS or kind == "atalho":
        raise TermError("Tipo de termo inválido.")
    if not normalize(names.get("pt")):
        raise TermError("O nome em português é obrigatório.")
    _check_parent(session, kind, parent_id)
    entries = [(lang, name, True) for lang, name in names.items()]
    entries += [(lang, s, False) for lang, items in (synonyms or {}).items() for s in items]
    labels = _labels(entries)
    if existing := _conflict(session, kind, [x.normalized for x in labels]):
        raise TermError(f"Já existe um termo com este nome ou sinônimo: {existing}.")
    term = Term(kind=kind, slug=_free_slug(session, kind, slugify(names["pt"], "termo")), parent_id=parent_id,
                labels=labels)
    session.add(term)
    session.flush()
    set_relations(session, term, related_ids)
    return term


def update_term(
    session: Session, term: Term, *, names: dict[str, str] | None = None,
    synonyms: dict[str, list[str]] | None = None, parent_id: int | None | type(...) = ...,
    is_active: bool | None = None, related_ids: Iterable[int] | None = None,
) -> set[int]:
    """Edita o termo e devolve os livros que precisam voltar ao índice de busca."""
    if names is not None or synonyms is not None:
        current = [(x.lang, x.label, x.is_preferred) for x in term.labels]
        preferred = [(k, v, True) for k, v in names.items()] if names is not None else [c for c in current if c[2]]
        others = (
            [(k, s, False) for k, v in synonyms.items() for s in v] if synonyms is not None
            else [c for c in current if not c[2]]
        )
        labels = _labels(preferred + others)
        if not any(x.is_preferred and x.lang == "pt" for x in labels):
            raise TermError("O nome em português é obrigatório.")
        if existing := _conflict(session, term.kind, [x.normalized for x in labels], ignore=term.id):
            raise TermError(f"Já existe um termo com este nome ou sinônimo: {existing}.")
        term.labels.clear()
        session.flush()
        term.labels.extend(labels)
    if parent_id is not ... and parent_id != term.parent_id:
        _check_parent(session, term.kind, parent_id, term.id)
        if parent_id is not None and session.scalar(select(func.count()).where(Term.parent_id == term.id)):
            if term.kind == "categoria":
                raise TermError("Esta área tem categorias; mova-as antes.")
        term.parent_id = parent_id
        session.flush()
        for work_id in works_with(session, [term.id]):
            rebuild_ancestors(session, work_id)
    if is_active is not None:
        term.is_active = is_active
    if related_ids is not None:
        set_relations(session, term, related_ids)
    session.flush()
    return works_with(session, [term.id])


def set_relations(session: Session, term: Term, related_ids: Iterable[int]) -> None:
    session.execute(delete(TermRelation).where((TermRelation.term_id == term.id) | (TermRelation.related_id == term.id)))
    for related in {r for r in related_ids if r != term.id}:
        if session.get(Term, related) is None:
            raise TermError("Termo relacionado não encontrado.")
        session.add_all([TermRelation(term_id=term.id, related_id=related),
                         TermRelation(term_id=related, related_id=term.id)])
    session.flush()


def related_terms(session: Session, term_id: int) -> list[Term]:
    return list(session.scalars(
        select(Term).options(selectinload(Term.labels)).join(TermRelation, TermRelation.related_id == Term.id)
        .where(TermRelation.term_id == term_id, Term.is_active, Term.merged_into_id.is_(None))
    ))


def merge_terms(session: Session, source: Term, target: Term) -> set[int]:
    """Junta ``source`` em ``target``: livros, sinônimos e relações passam; o endereço antigo redireciona."""
    if source.id == target.id or source.kind != target.kind:
        raise TermError("Só dá para juntar dois termos diferentes do mesmo tipo.")
    if target.merged_into_id is not None or source.merged_into_id is not None:
        raise TermError("Um dos termos já foi juntado a outro.")
    if source.id in {t.id for t in ancestors(session, target)}:
        raise TermError("O termo que fica está dentro do que sairia.")
    works = works_with(session, [source.id])
    direct = set(session.scalars(
        select(WorkTerm.work_id).where(WorkTerm.term_id == source.id, WorkTerm.is_direct)
    ))
    have = {(x.lang, x.normalized) for x in target.labels}
    for label in source.labels:
        if (label.lang, label.normalized) not in have:
            target.labels.append(TermLabel(lang=label.lang, label=label.label, normalized=label.normalized))
    session.execute(update(Term).where(Term.parent_id == source.id).values(parent_id=target.id))
    related = {t.id for t in related_terms(session, source.id)} | {t.id for t in related_terms(session, target.id)}
    set_relations(session, source, ())
    set_relations(session, target, related - {source.id, target.id})
    session.execute(update(Term).where(Term.merged_into_id == source.id).values(merged_into_id=target.id))
    source.merged_into_id, source.is_active, source.parent_id = target.id, False, None
    session.flush()
    for work_id in works:
        links = {x.term_id: x for x in session.scalars(select(WorkTerm).where(WorkTerm.work_id == work_id))}
        origin = links[source.id].origin
        if work_id in direct:
            if target.id in links:
                links[target.id].is_direct = True
            else:
                session.add(WorkTerm(work_id=work_id, term_id=target.id, kind=target.kind, origin=origin))
        session.delete(links[source.id])
        session.flush()
        rebuild_ancestors(session, work_id)
    return works


def works_with(session: Session, term_ids: Iterable[int]) -> set[int]:
    return set(session.scalars(select(WorkTerm.work_id).where(WorkTerm.term_id.in_(list(term_ids)))))


def set_work_terms(session: Session, work: Work, term_ids: Iterable[int], origin: str = "manual") -> None:
    """Troca a classificação direta do livro e recalcula os ancestrais."""
    wanted: dict[int, Term] = {}
    for term_id in term_ids:
        term = session.get(Term, term_id)
        if term is None or term.kind == "atalho":
            raise TermError("Termo não encontrado.")
        term = resolve(session, term)
        wanted[term.id] = term
    session.execute(delete(WorkTerm).where(WorkTerm.work_id == work.id))
    session.add_all(WorkTerm(work_id=work.id, term_id=t.id, kind=t.kind, origin=origin) for t in wanted.values())
    session.flush()
    rebuild_ancestors(session, work.id)


def rebuild_ancestors(session: Session, work_id: int) -> None:
    session.execute(delete(WorkTerm).where(WorkTerm.work_id == work_id, WorkTerm.is_direct.is_(False)))
    direct = {t.id: t for t in session.scalars(select(Term).join(WorkTerm).where(WorkTerm.work_id == work_id))}
    extra = {a.id: a for t in direct.values() for a in ancestors(session, t) if a.id not in direct}
    session.add_all(WorkTerm(work_id=work_id, term_id=a.id, kind=a.kind, is_direct=False) for a in extra.values())
    session.flush()
    session.expire_all()


def sync_seed(session: Session, path: Path = SEED_FILE) -> int:
    """Acrescenta os termos do arquivo que ainda não existem. Nunca altera o que o administrador editou."""
    entries = json.loads(path.read_text(encoding="utf-8"))
    known = dict(session.execute(select(Term.seed_key, Term.id).where(Term.seed_key.is_not(None))).tuples().all())
    created: list[tuple[Term, dict]] = []
    for position, entry in enumerate(entries):
        key = f"{entry['kind']}:{entry['id']}"
        if key in known:
            continue
        labels = _labels(
            [(lang, name, True) for lang, name in entry["names"].items()]
            + [(lang, s, False) for lang, items in entry.get("synonyms", {}).items() for s in items]
        )
        if _conflict(session, entry["kind"], [x.normalized for x in labels]):
            continue  # o administrador já criou um equivalente
        parent = entry.get("parent")
        term = Term(
            kind=entry["kind"], slug=_free_slug(session, entry["kind"], entry["id"]), seed_key=key, labels=labels,
            parent_id=known.get(f"{entry['kind']}:{parent}") if parent else None, position=position,
            shortcut=json.dumps(entry["shortcut"], ensure_ascii=False) if entry.get("shortcut") else "",
        )
        session.add(term)
        session.flush()
        known[key] = term.id
        created.append((term, entry))
    for term, entry in created:
        for related in entry.get("related", []):
            other = known.get(f"tema:{related}")
            if other and other != term.id and session.get(TermRelation, (term.id, other)) is None:
                session.add_all([TermRelation(term_id=term.id, related_id=other),
                                 TermRelation(term_id=other, related_id=term.id)])
                session.flush()
    return len(created)
