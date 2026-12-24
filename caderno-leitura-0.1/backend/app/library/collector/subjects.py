"""Assuntos da fonte -> termos da biblioteca (FR-009).

A decisão do administrador (``mapa_assunto``) vale antes do arquivo inicial. O assunto original fica em
``work_subjects``: mudar o mapa reclassifica o catálogo sem baixar nada, e a classificação manual nunca é trocada.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.library.models import SubjectMap, Term, Work, WorkSubject, WorkTerm
from app.library.search import index_work
from app.library.terms import resolve, set_work_terms
from app.library.text import normalize

MAP_FILE = Path(__file__).resolve().parents[2] / "data" / "library_subject_map.json"
AUTO = "mapa"
MAX_BY_KIND = {"categoria": 3, "tema": 8, "epoca": 2, "lugar": 3, "genero": 2}
CENTURIES = {"16": "seculo-xvi", "17": "seculo-xvii", "18": "seculo-xviii", "19": "seculo-xix", "20": "seculo-xx",
             "21": "seculo-xxi"}
# Num romance passado em Portugal, "Portugal -- History -- Fiction" dá lugar e época, mas o livro não é de História.
FICTION_FORMS = {"fiction", "juvenile fiction", "drama", "poetry", "juvenile drama", "juvenile poetry"}
FORM_KINDS = ("tema", "epoca", "lugar")
SPAN = re.compile(r"(?:^|[\s,(])(\d{3,4})-(\d{3,4})\b(?! B\.?C)")
# "Socrates, 470 BC-399 BC", "Faust, -approximately 1540", "Pinocchio (Fictitious character)": alguém, não um tema.
SOMEONE = re.compile(r"\d{3,4}\??(?: B\.?C\.?)?-|-(?:approximately |active )?\d{3,4}"
                     r"|\((?:fictitious|legendary|mythological|biblical) (?:character|figure|person)s?\)", re.I)
CENTURY = re.compile(r"^(\d\d)th century$|^(20th|21st) century$")


@dataclass
class Mapping:
    """Termos por assunto normalizado. ``None`` de ``find`` quer dizer "ninguém decidiu ainda"."""

    table: dict[tuple[str, str], tuple[str, ...]] = field(default_factory=dict)

    def find(self, scheme: str, value: str) -> tuple[str, ...] | None:
        return self.table.get((scheme, normalize(value)))


@lru_cache(maxsize=1)
def initial_map() -> dict[tuple[str, str], tuple[str, ...]]:
    data = json.loads(MAP_FILE.read_text(encoding="utf-8"))
    return {(scheme, normalize(value)): tuple(terms) for scheme, entries in data.items() for value, terms in entries.items()}


def _period(part: str, *, dated: bool) -> tuple[str, ...]:
    if century := CENTURY.match(part):
        return (f"epoca:{CENTURIES[(century[1] or century[2])[:2]]}",) if (century[1] or century[2])[:2] in CENTURIES else ()
    if dated and (span := SPAN.search(part)):
        middle = (int(span[1]) + int(span[2])) // 2
        if 500 <= middle <= 1500:
            return ("epoca:idade-media",)
        slug = CENTURIES.get(str((middle - 1) // 100 + 1))
        return (f"epoca:{slug}",) if slug else ()
    return ()


def _place(part: str, mapping: Mapping) -> tuple[str, ...]:
    """"Sevilla (Spain)" -> Spain, quando a cidade não está no mapa."""
    inside = re.search(r"\(([^():]+)(?: : [^()]+)?\)$", part)
    found = mapping.find("lcsh", inside[1]) if inside else None
    return tuple(t for t in found or () if t.startswith("lugar:"))


def _heading(value: str, mapping: Mapping) -> tuple[list[str], list[str]]:
    """Termos de um cabeçalho e as partes que ninguém mapeou."""
    if (whole := mapping.find("lcsh", value)) is not None:
        return list(whole), []
    parts = [p.strip() for p in value.split(" -- ") if p.strip()]
    lowered = {p.lower() for p in parts}
    is_fiction = bool(lowered & FICTION_FORMS)
    terms, unknown = [], []
    for i, part in enumerate(parts):
        found = mapping.find("lcsh", part)
        if found is None:
            found = _period(part, dated=i > 0 and "history" in lowered) or _place(part, mapping)
            if not found and not SOMEONE.search(part):
                unknown.append(part)
        if is_fiction and part.lower() not in FICTION_FORMS:
            found = tuple(t for t in found if t.split(":")[0] in FORM_KINDS)
        terms += found
    return terms, unknown


def _class(value: str, mapping: Mapping) -> tuple[str, ...] | None:
    letters = re.match(r"[A-Z]+", value.upper())
    for key in dict.fromkeys([value, letters[0] if letters else value, value[:1]]):
        if (found := mapping.find("lcc", key)) is not None:
            return found
    return None


def translate(subjects: Iterable[tuple[str, str]], mapping: Mapping) -> tuple[list[str], list[tuple[str, str]]]:
    """Chaves ``tipo:slug`` na ordem de confiança e os assuntos sem correspondência."""
    subjects = list(subjects)
    ranked: list[str] = []
    unknown: list[tuple[str, str]] = []
    weights: Counter[str] = Counter()
    for scheme, value in subjects:
        if scheme == "lcc":
            found = _class(value, mapping)
            if found is None:
                unknown.append((scheme, value))
            for term in found or ():
                weights[term] += 4
        elif scheme == "lcsh":
            found, missing = _heading(value, mapping)
            unknown += [(scheme, m) for m in missing]
            for term in found:
                weights[term] += 3
    # As estantes são amplas: dão gênero e tema, e a categoria só quando nada melhor a definiu.
    has_category = any(t.startswith("categoria:") and t != "categoria:literatura" for t in weights)
    for scheme, value in subjects:
        if scheme == "estante":
            for term in mapping.find(scheme, value) or ():
                if not (term.startswith("categoria:") and has_category):
                    weights[term] += 1
    ranked = sorted(weights, key=lambda t: (-weights[t], t))
    return ranked, list(dict.fromkeys(unknown))


class Classifier:
    """Traduz para números de termos do catálogo, seguindo junções e tirando o pai quando o filho já está."""

    def __init__(self, session: Session) -> None:
        self._session = session
        rows = list(session.scalars(select(Term).where(Term.kind != "atalho")))
        self._parents = {t.id: t.parent_id for t in rows}
        self._keys: dict[str, Term] = {f"{t.kind}:{t.slug}": t for t in rows}
        self._keys.update({t.seed_key: t for t in rows if t.seed_key})
        self._by_id = {t.id: t for t in rows}
        table = dict(initial_map())
        for row in session.scalars(select(SubjectMap)):
            table[(row.scheme, row.value)] = tuple(f"id:{i}" for i in json.loads(row.term_ids))
        self.mapping = Mapping(table)
        # "id:N" precisa do tipo para as regras de ficção e de limite.
        self.mapping.table = {k: tuple(self._typed(v)) for k, v in table.items()}

    def _typed(self, values: tuple[str, ...]):
        for value in values:
            if not value.startswith("id:"):
                yield value
            elif (term := self._by_id.get(int(value[3:]))) is not None:
                yield f"{term.kind}:{term.slug}"

    def classify(self, subjects: Iterable[tuple[str, str]]) -> tuple[list[int], list[tuple[str, str]]]:
        keys, unknown = translate(subjects, self.mapping)
        terms: dict[int, Term] = {}
        for key in keys:
            term = self._keys.get(key)
            if term is None:
                continue
            if term.merged_into_id is not None:
                term = resolve(self._session, term)
            if term.is_active:
                terms.setdefault(term.id, term)
        above = {p for t in terms.values() for p in self._ancestors(t.id)}
        room = Counter(MAX_BY_KIND)
        chosen = []
        for term in terms.values():
            if term.id not in above and room[term.kind] > 0:
                room[term.kind] -= 1
                chosen.append(term.id)
        return chosen, unknown

    def _ancestors(self, term_id: int):
        seen = {term_id}
        while (term_id := self._parents.get(term_id)) and term_id not in seen:
            seen.add(term_id)
            yield term_id

    def themes(self, subjects: Iterable[tuple[str, str]]) -> frozenset[str]:
        """Só os temas, sem consultar o banco: usado na escolha da semana, com o catálogo inteiro da fonte."""
        return frozenset(k for k in translate(subjects, self.mapping)[0] if k.startswith("tema:"))


def is_manual(work: Work) -> bool:
    return any(x.is_direct and x.origin != AUTO for x in work.term_links)


def classify_work(session: Session, work: Work, classifier: Classifier) -> bool:
    """Aplica o mapa ao livro. Devolve ``False`` se a classificação é manual e por isso ficou como está."""
    if is_manual(work):
        return False
    subjects = list(session.execute(
        select(WorkSubject.scheme, WorkSubject.value).where(WorkSubject.work_id == work.id).order_by(WorkSubject.id)
    ).tuples())
    set_work_terms(session, work, classifier.classify(subjects)[0], origin=AUTO)
    return True


def decide(session: Session, scheme: str, value: str, term_ids: list[int]) -> list[int]:
    """Guarda a decisão e reclassifica todos os livros já coletados com aquele assunto; devolve os livros mudados."""
    key = normalize(value)
    row = session.get(SubjectMap, (scheme, key)) or SubjectMap(scheme=scheme, value=key)
    row.term_ids = json.dumps(sorted(set(term_ids)))
    session.add(row)
    session.flush()
    affected = [
        work_id for work_id, original in session.execute(
            select(WorkSubject.work_id, WorkSubject.value).where(WorkSubject.scheme == scheme)).tuples()
        if key == normalize(original) or (scheme == "lcsh" and key in {normalize(p) for p in original.split(" -- ")})
    ]
    classifier, changed = Classifier(session), []
    for work_id in dict.fromkeys(affected):
        work = session.get(Work, work_id)
        if classify_work(session, work, classifier):
            index_work(session, work_id)
            changed.append(work_id)
    return changed


def queue(session: Session, limit: int = 100) -> list[tuple[str, str, int]]:
    """Assuntos sem correspondência nos livros já coletados, do mais frequente ao menos."""
    classifier = Classifier(session)
    books: dict[int, list[tuple[str, str]]] = {}
    for work_id, scheme, value in session.execute(
        select(WorkSubject.work_id, WorkSubject.scheme, WorkSubject.value).join(Work).where(Work.status != "retirada")
    ).tuples():
        books.setdefault(work_id, []).append((scheme, value))
    counts: Counter[tuple[str, str]] = Counter()
    for subjects in books.values():
        counts.update(translate(subjects, classifier.mapping)[1])
    return [(s, v, n) for (s, v), n in sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:limit]]


def theme_counts(session: Session) -> Counter[str]:
    from sqlalchemy import func

    rows = session.execute(
        select(Term.slug, func.count()).join(WorkTerm, WorkTerm.term_id == Term.id).join(Work, Work.id == WorkTerm.work_id)
        .where(Term.kind == "tema", Work.status != "retirada").group_by(Term.id)
    )
    return Counter({f"tema:{slug}": n for slug, n in rows})
