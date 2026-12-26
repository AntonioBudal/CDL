"""Specs 137 e 138: levar um livro da biblioteca pública para os estudos de quem está logado e guardar anotações no capítulo certo.

Fica fora de ``library_public``: lá nenhuma rota abre o banco do acervo.
"""
from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, StringConstraints
from sqlalchemy.orm import Session

from app.dependencies import CurrentUser, DatabaseSession, Identifier
from app.library import catalog
from app.library.db import LibrarySession
from app.library.models import Work
from app.library.reading import ReadingError
from app.schemas.common import InputModel
from app.services.library_to_study import UnknownChapter, find_in_studies, study_chapter, take_to_studies

logger = logging.getLogger(__name__)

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


class ChapterWanted(InputModel):
    """Só a posição: o nome vem sempre da biblioteca. Nula, o livro não tem capítulos."""
    anchor: Annotated[str, StringConstraints(min_length=1, max_length=210)] | None


class ChapterFound(BaseModel):
    book_id: int
    chapter_id: int


@router.post("/{work_id}/chapters", response_model=ChapterFound, summary="Achar ou criar o capítulo de uma anotação")
def chapter_for_note(
    work_id: Identifier, payload: ChapterWanted, current_user: CurrentUser, session: DatabaseSession, library: LibrarySession,
):
    try:
        book_id, chapter_id = study_chapter(session, current_user.id, _work(library, work_id), payload.anchor)
    except UnknownChapter:
        raise HTTPException(422, detail="Este capítulo não foi encontrado no livro.") from None
    except ReadingError:
        logger.exception("Capítulos da obra %s indisponíveis", work_id)
        raise HTTPException(503, detail="O texto deste livro não está disponível agora.") from None
    return ChapterFound(book_id=book_id, chapter_id=chapter_id)
