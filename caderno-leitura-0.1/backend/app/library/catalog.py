"""Obras: ficha, arquivos, publicação, retirada, edições e livros parecidos."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import timedelta

from sqlalchemy import case, func, select, update
from sqlalchemy.orm import Session, selectinload

from app.db.types import utc_now
from app.library.models import (
    CollectItem,
    Contribution,
    LibraryFile,
    Person,
    RemovalRequest,
    Term,
    Work,
    WorkSubject,
    WorkTerm,
)
from app.library.pdf_check import PdfInfo
from app.library.rights import CONFERIR, LIVRE, RECUSADO, PersonRights, RightsResult, evaluate_rights
from app.library.search import index_work
from app.library.storage import FileStore, IncomingFile
from app.library.terms import set_work_terms
from app.library.text import normalize, slugify

MIN_JUSTIFICATION = 20
CONTACT_RETENTION = timedelta(days=90)
SIMILAR_WEIGHTS = {"tema": 4, "categoria": 1, "genero": 1, "epoca": 1, "lugar": 1}


class CatalogError(ValueError):
    """Operação recusada; ``reasons`` explica ao administrador."""

    def __init__(self, message: str, reasons: tuple[str, ...] = ()) -> None:
        super().__init__(message)
        self.reasons = reasons


class DuplicateFile(CatalogError):
    pass


@dataclass
class PersonInput:
    name: str
    role: str
    birth_year: int | None = None
    death_year: int | None = None
    aliases: str = ""
    is_anonymous: bool = False


@dataclass
class WorkInput:
    title: str
    language: str
    people: list[PersonInput] = field(default_factory=list)
    term_ids: list[int] = field(default_factory=list)
    subtitle: str = ""
    original_title: str = ""
    year: int | None = None
    description: str = ""
    group_key: str = ""
    license_code: str = ""
    license_url: str = ""
    source_name: str = ""
    source_url: str = ""


def public_slug(work: Work) -> str:
    return f"{work.id}-{work.slug}"


def people_by_role(work: Work, role: str) -> list[Person]:
    return [c.person for c in work.contributions if c.role == role]


def author_line(work: Work) -> str:
    people = people_by_role(work, "autor") or people_by_role(work, "organizador")
    return ", ".join(p.name for p in people)


def _with_details(query):
    return query.options(
        selectinload(Work.contributions).selectinload(Contribution.person), selectinload(Work.files),
        selectinload(Work.term_links).selectinload(WorkTerm.term).selectinload(Term.labels),
    )


def get_work(session: Session, work_id: int) -> Work | None:
    return session.scalar(_with_details(select(Work).where(Work.id == work_id)).execution_options(
        populate_existing=True))


def get_public_work(session: Session, work_id: int) -> Work | None:
    work = get_work(session, work_id)
    return work if work is not None and work.status == "publicada" else None


def current_rights(work: Work) -> RightsResult:
    people = [
        PersonRights(c.person.name, c.role, c.person.death_year, c.person.birth_year, c.person.is_anonymous)
        for c in work.contributions
    ]
    return evaluate_rights(people, work.license_code, work.license_url, utc_now().date())


def _person(session: Session, data: PersonInput) -> Person:
    """Reaproveita a pessoa só com nome **e** anos iguais; homônimos com anos diferentes ficam separados."""
    normalized = normalize(data.name)
    if not normalized:
        raise CatalogError("Toda pessoa precisa de um nome.")
    person = session.scalar(select(Person).where(
        Person.normalized_name == normalized, Person.birth_year.is_(data.birth_year),
        Person.death_year.is_(data.death_year), Person.is_anonymous.is_(data.is_anonymous),
    ).limit(1))
    if person is None:
        person = Person(name=" ".join(data.name.split()), normalized_name=normalized, birth_year=data.birth_year,
                        death_year=data.death_year, is_anonymous=data.is_anonymous)
        session.add(person)
    if data.aliases and normalize(data.aliases) not in normalize(person.aliases):
        person.aliases = f"{person.aliases}; {data.aliases}".strip("; ")
    session.flush()
    return person


def _apply(session: Session, work: Work, data: WorkInput) -> None:
    if not normalize(data.title):
        raise CatalogError("O título é obrigatório.")
    for name in ("subtitle", "original_title", "description", "license_url", "source_name", "source_url"):
        setattr(work, name, getattr(data, name).strip())
    work.title = " ".join(data.title.split())
    work.slug = slugify(work.title)
    work.language, work.year = data.language.strip().lower(), data.year
    work.license_code = data.license_code.strip().lower()
    work.group_key = normalize(data.group_key).replace(" ", "-")[:160] or None
    session.add(work)
    session.flush()
    wanted: dict[tuple[int, str], int] = {}
    for position, person in enumerate(data.people):
        wanted.setdefault((_person(session, person).id, person.role), position)
    work.contributions.clear()
    session.flush()
    work.contributions.extend(
        Contribution(person_id=person_id, role=role, position=position)
        for (person_id, role), position in wanted.items()
    )
    session.flush()
    set_work_terms(session, work, data.term_ids)


def create_work(session: Session, data: WorkInput) -> Work:
    work = Work(title=data.title, slug="livro", language=data.language)
    _apply(session, work, data)
    return get_work(session, work.id)


def update_work(session: Session, work: Work, data: WorkInput) -> Work:
    """Edita a ficha. Se a base de direitos mudar para pior, o livro publicado volta para conferência."""
    before = current_rights(work)
    _apply(session, work, data)
    work = get_work(session, work.id)
    after = current_rights(work)
    if before != after:
        work.rights_note, work.rights_reviewed_by, work.rights_reviewed_at = "", "", None
    if work.status == "publicada":
        reasons = pending(work)
        if after.status != LIVRE and not work.rights_note:
            reasons = [*reasons, *after.reasons]
        if reasons:
            work.status, work.status_reason = "conferencia", " ".join(reasons)
        else:
            work.rights_basis = after.basis or work.rights_basis
    index_work(session, work.id)
    return get_work(session, work.id)


def add_subjects(session: Session, work: Work, subjects: list[tuple[str, str]]) -> None:
    session.add_all(WorkSubject(work_id=work.id, scheme=s, value=v) for s, v in dict.fromkeys(subjects))
    session.flush()


def attach_pdf(
    session: Session, work: Work, incoming: IncomingFile, info: PdfInfo, store: FileStore, *, is_generated: bool = False
) -> LibraryFile:
    """Troca o PDF do livro. O arquivo antigo só é apagado por ``delete_unused`` depois do commit."""
    existing = session.scalar(select(LibraryFile).where(LibraryFile.sha256 == incoming.sha256))
    if existing is not None:
        if existing.work_id == work.id:
            raise DuplicateFile("Este arquivo já é o PDF deste livro.")
        raise DuplicateFile(f"Este arquivo já está na biblioteca, em \"{existing.work.title}\" (nº {existing.work_id}).")
    work.files.clear()
    session.flush()
    file = LibraryFile(work_id=work.id, format="pdf", sha256=incoming.sha256, size=incoming.size, pages=info.pages,
                       is_generated=is_generated, warnings=" ".join(info.warnings))
    session.add(file)
    session.flush()
    store.commit(incoming, "pdf")
    if info.warnings and work.status == "publicada":
        work.status, work.status_reason = "conferencia", file.warnings
        index_work(session, work.id)
    return file


def delete_unused(session: Session, store: FileStore, sha256: str) -> None:
    if session.scalar(select(LibraryFile.id).where(LibraryFile.sha256 == sha256)) is None:
        store.delete(sha256, "pdf")


def pending(work: Work) -> list[str]:
    reasons = []
    if not work.files:
        reasons.append("Falta o arquivo PDF.")
    if not any(link.kind == "categoria" for link in work.term_links):
        reasons.append("Falta ao menos uma categoria.")
    return reasons


def _sync_collected(session: Session, work: Work, stage: str) -> None:
    """A decisão do administrador também vale para o registro do coletor (spec 131)."""
    session.execute(update(CollectItem).where(CollectItem.work_id == work.id)
                    .values(stage=stage, reason=work.status_reason))


def publish(session: Session, work: Work, *, reviewer: str = "", justification: str = "") -> Work:
    """Publica se os direitos estiverem livres. Na dúvida, exige justificativa escrita do administrador."""
    work = get_work(session, work.id)
    if missing := pending(work):
        raise CatalogError("O livro ainda não pode ser publicado.", tuple(missing))
    rights = current_rights(work)
    doubts = list(rights.reasons) + [f.warnings for f in work.files if f.warnings]
    justification = " ".join(justification.split())
    if rights.status == RECUSADO:
        raise CatalogError("Este livro não pode ser publicado.", tuple(doubts))
    if rights.status == CONFERIR or doubts:
        if not reviewer or len(justification) < MIN_JUSTIFICATION:
            work.status, work.status_reason = "conferencia", " ".join(doubts)
            index_work(session, work.id)
            raise CatalogError("O livro precisa de conferência.", tuple(doubts))
        work.rights_note, work.rights_reviewed_by, work.rights_reviewed_at = justification, reviewer, utc_now()
    work.rights_basis = rights.basis or "conferencia_manual"
    work.status, work.status_reason = "publicada", ""
    work.published_at = work.published_at or utc_now()
    _sync_collected(session, work, "publicada")
    index_work(session, work.id)
    return get_work(session, work.id)


def withdraw(session: Session, work: Work, reason: str) -> Work:
    """Tira do ar. O registro fica, para o coletor nunca trazer o livro de volta."""
    work.status, work.status_reason = "retirada", " ".join(reason.split())
    _sync_collected(session, work, "recusada")
    index_work(session, work.id)
    return work


def editions(session: Session, work: Work) -> list[Work]:
    if not work.group_key:
        return []
    return list(session.scalars(_with_details(
        select(Work).where(Work.group_key == work.group_key, Work.id != work.id, Work.status == "publicada")
        .order_by(Work.language, Work.title).limit(30)
    )))


def similar(session: Session, work: Work, limit: int = 6) -> list[Work]:
    """Livros com mais termos em comum; tema pesa mais. Outras edições da mesma obra ficam de fora."""
    term_ids = [link.term_id for link in work.term_links if link.is_direct]
    if not term_ids:
        return []
    score = func.sum(case(SIMILAR_WEIGHTS, value=WorkTerm.kind, else_=1))
    query = (
        select(WorkTerm.work_id).join(Work, Work.id == WorkTerm.work_id)
        .where(WorkTerm.term_id.in_(term_ids), Work.id != work.id, Work.status == "publicada")
        .group_by(WorkTerm.work_id).having(score > 1)
        .order_by(score.desc(), (Work.language == work.language).desc(), Work.downloads.desc(), Work.id).limit(limit)
    )
    if work.group_key:
        query = query.where((Work.group_key.is_(None)) | (Work.group_key != work.group_key))
    ids = list(session.scalars(query))
    works = {w.id: w for w in session.scalars(_with_details(select(Work).where(Work.id.in_(ids))))}
    return [works[i] for i in ids]


def count_download(session: Session, work_id: int) -> None:
    # Só o total por livro; updated_at não muda, porque a ficha não mudou.
    session.execute(update(Work).where(Work.id == work_id)
                    .values(downloads=Work.downloads + 1, updated_at=Work.updated_at))


def purge_contacts(session: Session) -> int:
    """Apaga o contato dos pedidos de remoção encerrados há mais de 90 dias."""
    result = session.execute(
        update(RemovalRequest).where(RemovalRequest.closed_at < utc_now() - CONTACT_RETENTION,
                                     RemovalRequest.contact != "").values(contact="")
    )
    return result.rowcount
