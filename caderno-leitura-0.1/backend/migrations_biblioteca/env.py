"""Alembic do ``catalogo.db`` (spec 130). Cadeia própria, sem relação com as migrações do ``caderno.db``."""
from alembic import context

from app.db.session import create_sqlite_engine
from app.db.types import UTCDateTime
from app.library.config import get_catalog_path
from app.library.models import LibraryBase


def render_item(type_, obj, autogen_context):
    return "sa.DateTime()" if type_ == "type" and isinstance(obj, UTCDateTime) else False


def include_object(obj, name, type_, reflected, compare_to):
    # O índice de busca FTS5 e as tabelas internas dele não fazem parte dos modelos.
    return not (type_ == "table" and name.startswith("work_search"))


engine = create_sqlite_engine(context.config.attributes.get("catalog_path") or get_catalog_path(), enable_foreign_keys=False)
try:
    with engine.connect() as connection:
        context.configure(
            connection=connection, target_metadata=LibraryBase.metadata, compare_type=True, compare_server_default=True,
            render_as_batch=True, render_item=render_item, include_object=include_object, transactional_ddl=True,
        )
        with context.begin_transaction():
            context.run_migrations()
        if connection.exec_driver_sql("PRAGMA foreign_key_check").fetchall():
            raise RuntimeError("Violação de chave estrangeira no catálogo depois da migração.")
finally:
    engine.dispose()
