from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Index, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.types import UTCDateTime, utc_now

if TYPE_CHECKING:
    from app.models.book import Book
    from app.models.study import Study


class Chapter(Base):
    __tablename__ = "chapters"
    __table_args__ = (
        CheckConstraint("length(trim(name)) > 0", name="name_not_blank"),
        CheckConstraint("position >= 0", name="position_non_negative"),
        Index("ix_chapters_book_id_position", "book_id", "position"),
        Index("ix_chapters_book_library_anchor", "book_id", "library_anchor", unique=True),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="RESTRICT"), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    position: Mapped[int] = mapped_column(default=0, server_default=text("0"), nullable=False)
    # Spec 138 (migração 0044): o mesmo capítulo no livro da biblioteca pública.
    library_anchor: Mapped[str | None] = mapped_column(Text, nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now,
        server_default=text("CURRENT_TIMESTAMP"), nullable=False,
    )

    book: Mapped[Book] = relationship(back_populates="chapters")
    studies: Mapped[list[Study]] = relationship(
        back_populates="chapter", order_by="Study.id", passive_deletes="all"
    )
