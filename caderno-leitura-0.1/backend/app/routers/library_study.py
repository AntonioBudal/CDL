"""Spec 137: levar um livro da biblioteca pública para os estudos de quem está logado.

Fica fora de ``library_public``: lá nenhuma rota abre o banco do acervo.
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.dependencies import CurrentUser, DatabaseSession, Identifier
from app.library import catalog
from app.library.db import LibrarySession
from app.library.models import Work
from app.services.library_to_study import find_in_studies, take_to_studies

router = APIRouter(prefix="/books/from-library", tags=["Livros"])


class InStudiesOut(BaseModel):
    book_id: int | None


class TakenOut(BaseModel):
    book_id: int
    created: bool
    cover_copied: bool


def _work(library: Session, work_id: int) -> Work:
    work = catalog.get_public_work(library, work_id)
    if work is None:
        raise HTTPException(404, detail="Não encontrado na biblioteca.")
    return work


@router.get("/{work_id}", response_model=InStudiesOut, summary="Saber se um livro da biblioteca já está nos meus estudos")
def in_studies(work_id: Identifier, current_user: CurrentUser, session: DatabaseSession, library: LibrarySession):
    return InStudiesOut(book_id=find_in_studies(session, current_user.id, _work(library, work_id)))


@router.post("/{work_id}", response_model=TakenOut, summary="Levar um livro da biblioteca para os meus estudos")
def take(work_id: Identifier, current_user: CurrentUser, session: DatabaseSession, library: LibrarySession):
    book_id, created, cover = take_to_studies(session, current_user.id, _work(library, work_id))
    return TakenOut(book_id=book_id, created=created, cover_copied=cover)
