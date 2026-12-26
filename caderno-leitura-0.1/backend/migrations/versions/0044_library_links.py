"""Vínculo opcional com a biblioteca pública (spec 138).

``books.library_work_id`` guarda o número do livro na biblioteca, e ``chapters.library_anchor``, a posição do capítulo nele. Sem chave
estrangeira, porque a biblioteca é outro banco. ``ADD COLUMN`` simples e anulável: nada muda no que já existe.

Revision ID: 0044_library_links
Revises: 0043_user_locale
"""
from alembic import op

revision = "0044_library_links"
down_revision = "0043_user_locale"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE books ADD COLUMN library_work_id INTEGER")
    op.execute("ALTER TABLE chapters ADD COLUMN library_anchor TEXT")
    # Não único: um livro na lixeira pode ter o mesmo número de outro em uso.
    op.create_index("ix_books_user_library_work", "books", ["user_id", "library_work_id"])
    op.create_index("ix_chapters_book_library_anchor", "chapters", ["book_id", "library_anchor"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_chapters_book_library_anchor", table_name="chapters")
    op.drop_index("ix_books_user_library_work", table_name="books")
    op.execute("ALTER TABLE chapters DROP COLUMN library_anchor")
    op.execute("ALTER TABLE books DROP COLUMN library_work_id")
