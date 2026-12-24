"""Administração da biblioteca (spec 130, US3 a US5). Só administradores; cada ação entra na auditoria."""
from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, Request, Response, UploadFile, status
from sqlalchemy import func, select
from starlette.responses import FileResponse
from sqlalchemy.orm import Session, selectinload

from app.dependencies import AdminUser, DatabaseSession
from app.db.types import utc_now
from app.library import catalog, search, terms
from app.library.backup import file_list_csv
from app.library.config import get_library_max_bytes
from app.library.covers.store import cover_file
from app.library.db import LibrarySession
from app.library.models import LibraryFile, RemovalRequest, Term, TermRelation, Work
from app.library.pdf_check import InvalidPdf, check_pdf
from app.library.storage import LibraryStorageError, get_store, receive, space_left, used_bytes
from app.library.text import normalize
from app.routers.library_public import file_out
from app.schemas.common import SQLITE_MAX_INTEGER
from app.schemas.library import (
    AdminTermOut,
    AdminTermRef,
    AdminWorkList,
    AdminWorkOut,
    AdminWorkRow,
    CloseRequestIn,
    LibrarySummary,
    MergeIn,
    PersonIn,
    PublishIn,
    RemovalRequestOut,
    RightsCheck,
    TermIn,
    TermUpdate,
    WithdrawIn,
    WorkIn,
)
from app.services.audit_service import log_security_event
from app.services.persistence import commit_changes

router = APIRouter(prefix="/admin/biblioteca", tags=["Administração da biblioteca"])
PositiveId = Annotated[int, Path(gt=0, le=SQLITE_MAX_INTEGER)]
CHUNK = 1024 * 1024
PAGE = 50


def _audit(session: Session, request: Request, admin, event: str, **details) -> None:
    log_security_event(session=session, event_type=event, request=request, user_id=admin.id,
                       actor_username=admin.username, details=details)
    commit_changes(session)


def _error(error: Exception, code: int = 422) -> HTTPException:
    return HTTPException(code, detail={"message": str(error), "reasons": list(getattr(error, "reasons", ()))})


def _work(library: Session, work_id: int) -> Work:
    work = catalog.get_work(library, work_id)
    if work is None:
        raise HTTPException(404, detail="Livro não encontrado.")
    return work


def _row(work: Work) -> dict:
    people = catalog.people_by_role(work, "autor") or catalog.people_by_role(work, "organizador")
    return dict(id=work.id, title=work.title, authors=[p.name for p in people], language=work.language,
                status=work.status, status_reason=work.status_reason, downloads=work.downloads,
                updated_at=work.updated_at)


def _work_out(work: Work) -> AdminWorkOut:
    file, rights = file_out(work), catalog.current_rights(work)
    copied = ("subtitle", "original_title", "year", "description", "license_code", "license_url", "source_name",
              "source_url", "rights_note", "rights_reviewed_by", "rights_reviewed_at")
    return AdminWorkOut(
        **_row(work), **{name: getattr(work, name) for name in copied}, slug=catalog.public_slug(work),
        group_key=work.group_key or "",
        people=[PersonIn(name=c.person.name, role=c.role, birth_year=c.person.birth_year,
                         death_year=c.person.death_year, aliases=c.person.aliases[:1000],
                         is_anonymous=c.person.is_anonymous) for c in work.contributions],
        terms=[AdminTermRef(id=x.term.id, kind=x.kind, slug=x.term.slug, label=terms.preferred_label(x.term))
               for x in work.term_links if x.is_direct],
        file=file, file_missing=bool(work.files) and file is None,
        file_warnings=" ".join(f.warnings for f in work.files if f.warnings),
        rights=RightsCheck(status=rights.status, basis=rights.basis, reasons=list(rights.reasons)),
    )


def _input(payload: WorkIn) -> catalog.WorkInput:
    data = payload.model_dump()
    data["people"] = [catalog.PersonInput(**p) for p in data["people"]]
    return catalog.WorkInput(**data)


@router.get("/resumo", response_model=LibrarySummary, summary="Situação da biblioteca")
def summary(library: LibrarySession, admin: AdminUser) -> LibrarySummary:
    store = get_store()
    files = list(library.execute(select(LibraryFile.work_id, LibraryFile.sha256, LibraryFile.format)))
    return LibrarySummary(
        by_status=dict(library.execute(select(Work.status, func.count()).group_by(Work.status)).tuples().all()),
        files=len(files), used_bytes=used_bytes(library), max_bytes=get_library_max_bytes(),
        free_bytes=max(0, space_left(library)),
        open_requests=library.scalar(select(func.count()).where(RemovalRequest.closed_at.is_(None))) or 0,
        missing_files=[w for w, sha, fmt in files if store.path_for(sha, fmt) is None][:100],
    )


# ------------------------------------------------------------------------------------------------ obras

@router.get("/obras", response_model=AdminWorkList, summary="Livros em qualquer estado")
def list_works(
    library: LibrarySession, admin: AdminUser,
    estado: Annotated[str, Query(pattern="^(|rascunho|conferencia|publicada|retirada)$")] = "",
    q: Annotated[str, Query(max_length=200)] = "", pagina: Annotated[int, Query(ge=1, le=10_000)] = 1,
) -> AdminWorkList:
    conditions = [Work.status == estado] if estado else []
    if needle := normalize(q):
        conditions.append(func.unaccent(Work.title).contains(needle, autoescape=True))
    total = library.scalar(select(func.count()).select_from(Work).where(*conditions)) or 0
    rows = library.scalars(
        select(Work).where(*conditions).order_by(Work.updated_at.desc(), Work.id.desc())
        .options(selectinload(Work.contributions).selectinload(catalog.Contribution.person))
        .offset((pagina - 1) * PAGE).limit(PAGE)
    )
    return AdminWorkList(total=total, items=[AdminWorkRow(**_row(w)) for w in rows])


@router.post("/obras", response_model=AdminWorkOut, status_code=status.HTTP_201_CREATED, summary="Criar ficha")
def create_work(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, payload: WorkIn
) -> AdminWorkOut:
    try:
        work = catalog.create_work(library, _input(payload))
    except (catalog.CatalogError, terms.TermError) as error:
        raise _error(error) from error
    library.commit()
    _audit(session, request, admin, "biblioteca_obra_criada", obra=work.id)
    return _work_out(work)


@router.get("/obras/{work_id}", response_model=AdminWorkOut, summary="Ficha completa")
def read_work(library: LibrarySession, admin: AdminUser, work_id: PositiveId) -> AdminWorkOut:
    return _work_out(_work(library, work_id))


@router.put("/obras/{work_id}", response_model=AdminWorkOut, summary="Editar ficha")
def update_work(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, work_id: PositiveId,
    payload: WorkIn,
) -> AdminWorkOut:
    try:
        work = catalog.update_work(library, _work(library, work_id), _input(payload))
    except (catalog.CatalogError, terms.TermError) as error:
        raise _error(error) from error
    library.commit()
    _audit(session, request, admin, "biblioteca_obra_editada", obra=work_id, estado=work.status)
    return _work_out(work)


def _chunks(upload: UploadFile) -> Iterator[bytes]:
    while chunk := upload.file.read(CHUNK):
        yield chunk


@router.post("/obras/{work_id}/arquivo", response_model=AdminWorkOut, summary="Enviar ou trocar o PDF")
def upload_file(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, work_id: PositiveId,
    arquivo: UploadFile,
) -> AdminWorkOut:
    work, store = _work(library, work_id), get_store()
    old = [f.sha256 for f in work.files]
    try:
        with receive(library, _chunks(arquivo)) as incoming:
            catalog.attach_pdf(library, work, incoming, check_pdf(incoming.path), store)
            library.commit()
    except LibraryStorageError as error:
        raise _error(error, 413) from error
    except catalog.DuplicateFile as error:
        raise _error(error, 409) from error
    except InvalidPdf as error:
        raise _error(error) from error
    for sha256 in old:
        catalog.delete_unused(library, store, sha256)
    _audit(session, request, admin, "biblioteca_arquivo_enviado", obra=work_id)
    return _work_out(_work(library, work_id))


@router.get("/obras/{work_id}/arquivo", summary="Abrir o PDF em qualquer estado")
def read_file(library: LibrarySession, admin: AdminUser, work_id: PositiveId) -> Response:
    """Para conferir antes de publicar. O endereço público continua negando livro não publicado."""
    work = _work(library, work_id)
    path = get_store().path_for(work.files[0].sha256, work.files[0].format) if work.files else None
    if path is None:
        raise HTTPException(404, detail="Este livro está sem o PDF.")
    return FileResponse(path, media_type="application/pdf", headers={
        "Content-Disposition": f'inline; filename="{work.slug}.pdf"', "Cache-Control": "private, no-store",
        "X-Robots-Tag": "noindex"})


@router.get("/obras/{work_id}/capa", summary="Capa do livro em qualquer estado", response_class=FileResponse)
def admin_cover(library: LibrarySession, admin: AdminUser, work_id: PositiveId) -> FileResponse:
    path = cover_file(_work(library, work_id), 240)
    if path is None:
        raise HTTPException(503, detail="Capa indisponível no momento.")
    return FileResponse(path, media_type="image/webp", headers={"Cache-Control": "private, no-store"})


@router.post("/obras/{work_id}/publicar", response_model=AdminWorkOut, summary="Publicar")
def publish_work(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, work_id: PositiveId,
    payload: PublishIn,
) -> AdminWorkOut:
    try:
        work = catalog.publish(library, _work(library, work_id), reviewer=admin.username,
                               justification=payload.justification)
    except catalog.CatalogError as error:
        library.commit()  # guarda o estado "em conferência" e o motivo
        raise _error(error) from error
    library.commit()
    _audit(session, request, admin, "biblioteca_obra_publicada", obra=work_id, com_justificativa=bool(work.rights_note))
    return _work_out(work)


@router.post("/obras/{work_id}/retirar", response_model=AdminWorkOut, summary="Tirar do ar")
def withdraw_work(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, work_id: PositiveId,
    payload: WithdrawIn,
) -> AdminWorkOut:
    catalog.withdraw(library, _work(library, work_id), payload.reason)
    library.commit()
    _audit(session, request, admin, "biblioteca_obra_retirada", obra=work_id)
    return _work_out(_work(library, work_id))


@router.get("/lista-de-arquivos.csv", summary="Fonte e SHA-256 de cada arquivo")
def export_files(library: LibrarySession, admin: AdminUser) -> Response:
    return Response(file_list_csv(library), media_type="text/csv; charset=utf-8", headers={
        "Content-Disposition": 'attachment; filename="biblioteca-arquivos.csv"', "Cache-Control": "no-store"})


# ------------------------------------------------------------------------------------------------ termos

def _terms_out(library: Session, items: Iterable[Term]) -> list[AdminTermOut]:
    items = list(items)
    counts = search.published_counts(library, [t.id for t in items])
    related: dict[int, list[int]] = {}
    for term_id, other in library.execute(select(TermRelation.term_id, TermRelation.related_id)):
        related.setdefault(term_id, []).append(other)
    result = []
    for t in items:
        synonyms: dict[str, list[str]] = {}
        for label in t.labels:
            if not label.is_preferred:
                synonyms.setdefault(label.lang, []).append(label.label)
        result.append(AdminTermOut(
            id=t.id, kind=t.kind, slug=t.slug, label=terms.preferred_label(t), synonyms=synonyms,
            names={x.lang: x.label for x in t.labels if x.is_preferred}, parent_id=t.parent_id,
            related_ids=related.get(t.id, []), is_active=t.is_active, count=counts.get(t.id, 0),
        ))
    return result


def _term(library: Session, term_id: int) -> Term:
    term = library.get(Term, term_id)
    if term is None or term.merged_into_id is not None or term.kind == "atalho":
        raise HTTPException(404, detail="Termo não encontrado.")
    return term


def _reindex(library: Session, work_ids: Iterable[int]) -> None:
    for work_id in work_ids:
        search.index_work(library, work_id)


@router.get("/termos", response_model=list[AdminTermOut], summary="Vocabulário")
def list_terms(library: LibrarySession, admin: AdminUser) -> list[AdminTermOut]:
    return _terms_out(library, library.scalars(
        select(Term).options(selectinload(Term.labels))
        .where(Term.merged_into_id.is_(None), Term.kind != "atalho").order_by(Term.kind, Term.position, Term.id)
    ))


@router.post("/termos", response_model=AdminTermOut, status_code=status.HTTP_201_CREATED, summary="Criar termo")
def create_term(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, payload: TermIn
) -> AdminTermOut:
    try:
        term = terms.create_term(library, **payload.model_dump())
    except terms.TermError as error:
        raise _error(error) from error
    library.commit()
    _audit(session, request, admin, "biblioteca_termo_criado", termo=term.slug, tipo=term.kind)
    return _terms_out(library, [term])[0]


@router.put("/termos/{term_id}", response_model=AdminTermOut, summary="Editar termo")
def update_term(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, term_id: PositiveId,
    payload: TermUpdate,
) -> AdminTermOut:
    term = _term(library, term_id)
    try:
        _reindex(library, terms.update_term(library, term, **payload.model_dump()))
    except terms.TermError as error:
        raise _error(error) from error
    library.commit()
    _audit(session, request, admin, "biblioteca_termo_editado", termo=term.slug, tipo=term.kind)
    return _terms_out(library, [_term(library, term_id)])[0]


@router.post("/termos/{term_id}/juntar", response_model=AdminTermOut, summary="Juntar em outro termo")
def merge_term(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, term_id: PositiveId,
    payload: MergeIn,
) -> AdminTermOut:
    source, target = _term(library, term_id), _term(library, payload.target_id)
    slug = source.slug
    try:
        _reindex(library, terms.merge_terms(library, source, target))
    except terms.TermError as error:
        raise _error(error) from error
    library.commit()
    _audit(session, request, admin, "biblioteca_termo_juntado", de=slug, para=target.slug)
    return _terms_out(library, [_term(library, payload.target_id)])[0]


# ------------------------------------------------------------------------------------------------ pedidos

def _request_out(item: RemovalRequest) -> RemovalRequestOut:
    copied = ("id", "work_id", "reason", "message", "contact", "created_at", "closed_at", "outcome", "outcome_note")
    return RemovalRequestOut(**{name: getattr(item, name) for name in copied}, work_title=item.work.title,
                             work_status=item.work.status)


@router.get("/pedidos", response_model=list[RemovalRequestOut], summary="Pedidos de remoção")
def list_requests(
    library: LibrarySession, admin: AdminUser, encerrados: Annotated[bool, Query()] = False
) -> list[RemovalRequestOut]:
    closed = RemovalRequest.closed_at.is_not(None) if encerrados else RemovalRequest.closed_at.is_(None)
    return [_request_out(r) for r in library.scalars(
        select(RemovalRequest).options(selectinload(RemovalRequest.work)).where(closed)
        .order_by(RemovalRequest.created_at.desc()).limit(200)
    )]


@router.post("/pedidos/{request_id}/encerrar", response_model=RemovalRequestOut, summary="Encerrar pedido")
def close_request(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, request_id: PositiveId,
    payload: CloseRequestIn,
) -> RemovalRequestOut:
    item = library.get(RemovalRequest, request_id)
    if item is None:
        raise HTTPException(404, detail="Pedido não encontrado.")
    if item.closed_at is not None:
        raise HTTPException(409, detail="Este pedido já foi encerrado.")
    if payload.outcome == "retirado" and item.work.status != "retirada":
        catalog.withdraw(library, item.work, f"Pedido de remoção nº {item.id}: {payload.note}")
    item.closed_at, item.outcome, item.outcome_note = utc_now(), payload.outcome, payload.note
    library.commit()
    _audit(session, request, admin, "biblioteca_pedido_encerrado", pedido=request_id, resultado=payload.outcome)
    return _request_out(item)
