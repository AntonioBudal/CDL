from datetime import date

from fastapi import APIRouter, File, HTTPException, Response, UploadFile, status
from sqlalchemy import asc, desc, false, or_, select, text

from app.dependencies import CurrentUser, DatabaseSession, Identifier
from app.models import Book, User
from app.models.category import book_categories
from app.schemas.book import BookCreate, BookPatch, BookRead
from app.schemas.cover import CoverResponse, CoverUrlRequest
from app.schemas.isbn import IsbnExistingBook, IsbnLookupResponse
from app.services import isbn_service
from app.schemas.export import ExportFormat, ExportOptions, ExportType
from app.schemas.sharing import ResourceOwnerSummary, VisibilityUpdateRequest
from app.services.category_service import assign_book_categories, get_descendant_category_ids
from app.services.sharing_service import can_read_book, update_book_visibility
from app.services.cover_service import (
    download_cover_from_url,
    process_and_save_cover,
    remove_book_cover,
    set_book_cover,
)
from app.services.export_service import generate_book_export
from app.services.persistence import (
    check_optimistic_lock,
    check_optimistic_version,
    commit_changes,
    get_or_404,
    get_user_resource_or_404,
)
from app.services.trash_service import permanent_delete_book, restore_book, trash_book

router = APIRouter(prefix="/books", tags=["Livros"])


@router.get("", response_model=list[BookRead], summary="Listar livros")
def list_books(
    session: DatabaseSession,
    current_user: CurrentUser,
    q: str | None = None,
    category: str | None = None,
    sort: str | None = None,
    order: str = "asc",
):
    query = select(Book).where(Book.deleted_at.is_(None), Book.user_id == current_user.id)

    if q and q.strip():
        term = f"%{q.strip()}%"
        query = query.where(
            or_(
                Book.title.ilike(term),
                Book.author.ilike(term),
                Book.subtitle.ilike(term),
            )
        )

    if category and category.strip():
        cat_id = category.strip()
        descendant_ids = get_descendant_category_ids(session, cat_id)
        if descendant_ids:
            query = query.where(
                Book.id.in_(
                    select(book_categories.c.book_id).where(
                        book_categories.c.category_id.in_(descendant_ids)
                    )
                )
            )
        else:
            query = query.where(text("0 = 1"))

    sort_column = {
        "title": Book.title,
        "author": Book.author,
        "created_at": Book.created_at,
        "updated_at": Book.updated_at,
        "year": Book.year,
        "id": Book.id,
    }.get((sort or "").lower(), Book.id)

    order_fn = desc if (order or "").lower() == "desc" else asc

    if sort in ("author", "year"):
        query = query.order_by(sort_column.is_(None), order_fn(sort_column), Book.id)
    else:
        query = query.order_by(order_fn(sort_column), Book.id)

    return session.scalars(query).all()


@router.get("/isbn/{isbn}", response_model=IsbnLookupResponse, summary="Buscar dados do livro pelo ISBN (sob demanda)")
def lookup_book_isbn(isbn: str, session: DatabaseSession, current_user: CurrentUser):
    """F0.11.04: consulta BrasilAPI e Open Library a partir do servidor; nada é gravado. Desligável por
    ``LEITORUM_ISBN_LOOKUP=off`` (404)."""
    if not isbn_service.isbn_lookup_enabled():
        raise HTTPException(status_code=404, detail="A busca por ISBN está desligada neste servidor.")
    try:
        isbn13 = isbn_service.normalize_isbn(isbn)
    except isbn_service.InvalidIsbnError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    try:
        found = isbn_service.lookup_isbn(isbn13)
    except isbn_service.IsbnServiceUnavailable as exc:
        raise HTTPException(status_code=503, detail="Não foi possível consultar agora. Tente de novo mais tarde.") from exc
    if found is None:
        raise HTTPException(status_code=404, detail="Não encontrei este ISBN na BrasilAPI nem na Open Library.")
    existing = session.scalar(
        select(Book).where(Book.user_id == current_user.id, Book.isbn == isbn13, Book.deleted_at.is_(None))
    )
    return IsbnLookupResponse(
        isbn=found.isbn,
        source=found.source,
        title=found.title,
        subtitle=found.subtitle,
        authors=found.authors,
        author="; ".join(found.authors),
        year=found.year,
        publisher=found.publisher,
        place=found.place,
        existing_book=IsbnExistingBook(id=existing.id, title=existing.title) if existing else None,
    )


@router.get("/{book_id}", response_model=BookRead, summary="Consultar livro")
def get_book(book_id: Identifier, session: DatabaseSession, current_user: CurrentUser):
    book = session.get(Book, book_id)
    if book is None or book.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")
    if not can_read_book(session, current_user.id, book):
        raise HTTPException(status_code=404, detail="Livro não encontrado.")

    book_read = BookRead.model_validate(book)
    book_read.can_edit = (book.user_id == current_user.id)
    if book.user_id != current_user.id:
        # F0.11.01: o estado de leitura é pessoal; leitores de livros compartilhados não o recebem.
        book_read.reading_state = None
        book_read.reading_started_on = None
        book_read.reading_finished_on = None
        book_read.library_work_id = None  # spec 138: de onde o livro veio também é pessoal
        owner_user = session.get(User, book.user_id)
        if owner_user:
            avatar_url = owner_user.profile.avatar_url if getattr(owner_user, "profile", None) else None
            book_read.owner = ResourceOwnerSummary(
                id=owner_user.id,
                username=owner_user.username,
                display_name=owner_user.display_name,
                avatar_url=avatar_url,
            )
    return book_read


@router.put("/{book_id}/visibility", response_model=BookRead, summary="Alterar visibilidade do livro")
def set_book_visibility(
    book_id: Identifier,
    payload: VisibilityUpdateRequest,
    session: DatabaseSession,
    current_user: CurrentUser,
):
    book = update_book_visibility(session, current_user.id, book_id, payload.visibility)
    commit_changes(session)
    session.refresh(book)
    book_read = BookRead.model_validate(book)
    book_read.can_edit = True
    return book_read


@router.post("/{book_id}/trash", response_model=BookRead, summary="Mover livro para a lixeira")
def trash_book_endpoint(book_id: Identifier, session: DatabaseSession, current_user: CurrentUser):
    return trash_book(session, book_id, user_id=current_user.id)


@router.post("/{book_id}/restore", response_model=BookRead, summary="Restaurar livro da lixeira")
def restore_book_endpoint(book_id: Identifier, session: DatabaseSession, current_user: CurrentUser):
    return restore_book(session, book_id, user_id=current_user.id)


@router.delete("/{book_id}/permanent", status_code=status.HTTP_204_NO_CONTENT, summary="Excluir livro permanentemente")
def permanent_delete_book_endpoint(book_id: Identifier, session: DatabaseSession, current_user: CurrentUser):
    permanent_delete_book(session, book_id, user_id=current_user.id)


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED, summary="Cadastrar livro")
def create_book(payload: BookCreate, session: DatabaseSession, current_user: CurrentUser):
    data = payload.model_dump(exclude={"category_ids"})
    book = Book(**data, user_id=current_user.id)
    if payload.category_ids:
        assign_book_categories(session, book, payload.category_ids)
    session.add(book)
    commit_changes(session)
    session.refresh(book)
    return book


def apply_reading_state_rules(book: Book, changes: dict, *, today: date) -> None:
    """F0.11.01: datas automáticas ao mudar o estado e fim nunca antes do início.

    "Lendo" sem início → início = hoje; "Lido" sem fim → fim = hoje (só quando vazias e não enviadas).
    """
    state = changes.get("reading_state", book.reading_state)
    started = changes.get("reading_started_on", book.reading_started_on)
    finished = changes.get("reading_finished_on", book.reading_finished_on)
    if "reading_state" in changes and changes["reading_state"] != book.reading_state:
        if state == "lendo" and started is None and "reading_started_on" not in changes:
            started = changes["reading_started_on"] = today
        if state == "lido" and finished is None and "reading_finished_on" not in changes:
            finished = changes["reading_finished_on"] = today
    if started is not None and finished is not None and finished < started:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A data de fim da leitura não pode ser anterior à data de início.",
        )


@router.patch("/{book_id}", response_model=BookRead, summary="Atualizar metadados do livro")
def update_book(book_id: Identifier, payload: BookPatch, session: DatabaseSession, current_user: CurrentUser):
    book = get_user_resource_or_404(session, Book, book_id, current_user.id, "Livro")
    if book.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")

    server_data = BookRead.model_validate(book).model_dump(mode="json")
    if payload.expected_version is not None:
        check_optimistic_version(
            current_version=book.version,
            expected_version=payload.expected_version,
            entity_id=book.id,
            entity_type="book",
            server_updated_at=book.updated_at,
            server_data=server_data,
            label="Livro",
        )
    elif payload.expected_updated_at is not None:
        check_optimistic_lock(
            book.updated_at,
            payload.expected_updated_at,
            label="Livro",
            entity_id=book.id,
            entity_type="book",
            server_version=book.version,
            server_data=server_data,
        )

    if "category_ids" in payload.model_fields_set:
        assign_book_categories(session, book, payload.category_ids or [])

    changes = payload.model_dump(exclude_unset=True, exclude={"expected_updated_at", "expected_version", "category_ids"})
    apply_reading_state_rules(book, changes, today=date.today())
    for name, value in changes.items():
        setattr(book, name, value)

    book.version += 1
    commit_changes(session)
    session.refresh(book)
    return book


@router.post("/{book_id}/cover", response_model=CoverResponse, summary="Fazer upload de capa do livro")
async def upload_book_cover(
    book_id: Identifier,
    session: DatabaseSession,
    current_user: CurrentUser,
    file: UploadFile = File(...),
):
    book = get_user_resource_or_404(session, Book, book_id, current_user.id, "Livro")
    if book.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")

    data = await file.read()
    filename = process_and_save_cover(data, session=session, user_id=current_user.id, book_id=book_id)
    updated_book = set_book_cover(session, book_id, filename)
    return CoverResponse(
        book_id=updated_book.id,
        cover_image=updated_book.cover_image,
        cover_url=f"/api/covers/{updated_book.cover_image}",
        updated_at=updated_book.updated_at,
        message="Capa atualizada com sucesso.",
    )


@router.post("/{book_id}/cover/url", response_model=CoverResponse, summary="Importar capa por URL direta")
def import_book_cover_url(
    book_id: Identifier,
    payload: CoverUrlRequest,
    session: DatabaseSession,
    current_user: CurrentUser,
):
    book = get_user_resource_or_404(session, Book, book_id, current_user.id, "Livro")
    if book.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")

    filename = download_cover_from_url(payload.url, session=session, user_id=current_user.id, book_id=book_id)
    updated_book = set_book_cover(session, book_id, filename)
    return CoverResponse(
        book_id=updated_book.id,
        cover_image=updated_book.cover_image,
        cover_url=f"/api/covers/{updated_book.cover_image}",
        updated_at=updated_book.updated_at,
        message="Capa importada com sucesso.",
    )


@router.delete("/{book_id}/cover", response_model=CoverResponse, summary="Remover capa do livro")
def delete_book_cover(book_id: Identifier, session: DatabaseSession, current_user: CurrentUser):
    book = get_user_resource_or_404(session, Book, book_id, current_user.id, "Livro")
    if book.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")
    updated_book = remove_book_cover(session, book_id)
    return CoverResponse(
        book_id=updated_book.id,
        cover_image=None,
        cover_url=None,
        updated_at=updated_book.updated_at,
        message="Capa removida com sucesso.",
    )


@router.get("/{book_id}/export", summary="Exportar anotações e estudos do livro")
def export_book(
    book_id: Identifier,
    session: DatabaseSession,
    current_user: CurrentUser,
    format: ExportFormat = ExportFormat.MARKDOWN,
    export_type: ExportType = ExportType.FULL,
    include_highlights: bool = True,
    exercise_mode: bool = False,
    include_notes: bool = True,
    include_sections: bool = True,
    include_source: bool = False,
    include_metadata: bool = True,
):
    book = session.get(Book, book_id)
    if book is None or book.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")
    if not can_read_book(session, current_user.id, book):
        raise HTTPException(status_code=404, detail="Livro não encontrado.")

    options = ExportOptions(
        format=format,
        export_type=export_type,
        include_highlights=include_highlights,
        exercise_mode=exercise_mode,
        include_notes=include_notes,
        include_sections=include_sections,
        include_source=include_source,
        include_metadata=include_metadata,
        # F0.11.01: estado de leitura só sai na exportação feita pelo dono.
        include_reading_state=(book.user_id == current_user.id),
    )
    content, filename, media_type = generate_book_export(session, book_id, options)
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
    }
    return Response(content=content.encode("utf-8"), media_type=media_type, headers=headers)

