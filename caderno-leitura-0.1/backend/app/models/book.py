from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.config import DEFAULT_OWNER_ID
from app.db.base import Base
from app.db.types import UTCDateTime, utc_now

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.chapter import Chapter
    from app.models.user import User


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        CheckConstraint("length(trim(title)) > 0", name="title_not_blank"),
        CheckConstraint("year IS NULL OR (year >= 1000 AND year <= 2100)", name="year_range"),
        CheckConstraint("visibility IN ('private', 'friends', 'public')", name="chk_book_visibility"),
        Index("ix_books_deleted_at", "deleted_at"),
        Index("ix_books_user_id", "user_id"),
        Index("ix_books_user_deleted", "user_id", "deleted_at"),
        Index("ix_books_sync", "user_id", "updated_at"),
        Index("ix_books_visibility", "visibility"),
        Index("ix_books_user_reading_state", "user_id", "reading_state"),
        Index("ix_books_user_isbn", "user_id", "isbn"),
        Index("ix_books_user_library_work", "user_id", "library_work_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        default=DEFAULT_OWNER_ID,
        server_default=text(f"'{DEFAULT_OWNER_ID}'"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(Text, nullable=False)
    author: Mapped[str | None] = mapped_column(Text, nullable=True)
    subtitle: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    version: Mapped[int] = mapped_column(Integer, default=1, server_default=text("1"), nullable=False)
    visibility: Mapped[str] = mapped_column(
        String(20), default="private", server_default=text("'private'"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now,
        server_default=text("CURRENT_TIMESTAMP"), nullable=False,
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        UTCDateTime(), default=None, server_default=None, nullable=True
    )
    cover_image: Mapped[str | None] = mapped_column(Text, nullable=True, default=None)
    # F0.11.01 (migração 0034): estado de leitura do livro; nulo = sem estado.
    reading_state: Mapped[str | None] = mapped_column(
        String(20),
        CheckConstraint(
            "reading_state IS NULL OR reading_state IN ('quero_ler', 'lendo', 'lido', 'abandonado')",
            name="chk_book_reading_state",
        ),
        nullable=True,
        default=None,
    )
    reading_started_on: Mapped[date | None] = mapped_column(Date, nullable=True, default=None)
    reading_finished_on: Mapped[date | None] = mapped_column(Date, nullable=True, default=None)
    # F0.11.04 (migração 0036): ISBN-13 sem separadores, editora e local de publicação.
    isbn: Mapped[str | None] = mapped_column(String(13), nullable=True, default=None)
    publisher: Mapped[str | None] = mapped_column(Text, nullable=True, default=None)
    publication_place: Mapped[str | None] = mapped_column(Text, nullable=True, default=None)
    # Spec 138 (migração 0044): número do livro na biblioteca pública. Sem chave estrangeira: ela fica em outro banco.
    library_work_id: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)

    chapters: Mapped[list[Chapter]] = relationship(
        back_populates="book",
        order_by="(Chapter.position, Chapter.id)",
        passive_deletes="all",
    )
    categories: Mapped[list[Category]] = relationship(
        "Category",
        secondary="book_categories",
        back_populates="books",
        order_by="Category.path",
    )
    user: Mapped[User] = relationship(back_populates="books")
