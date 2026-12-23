"""Engine e sessão do ``catalogo.db`` e aplicação das migrações próprias da biblioteca."""
from __future__ import annotations

import logging
import sqlite3
from collections.abc import Iterator
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, HTTPException
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.core.storage import StorageError
from app.db.session import create_sqlite_engine
from app.library.config import get_catalog_path, get_library_dir, is_library_enabled

logger = logging.getLogger(__name__)
UNAVAILABLE = "Biblioteca indisponível no momento."
MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations_biblioteca"


class LibraryUnavailable(RuntimeError):
    """Catálogo ausente ou HD desconectado. Nunca é resolvido criando um banco vazio."""


def alembic_config(path: Path):
    from alembic.config import Config

    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR).replace("%", "%%"))
    config.set_main_option("path_separator", "os")
    config.attributes["catalog_path"] = path
    return config


def current_revision(path: Path) -> str | None:
    connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        row = connection.execute("SELECT version_num FROM alembic_version").fetchone()
    except sqlite3.OperationalError:
        return None
    finally:
        connection.close()
    return str(row[0]) if row else None


def ensure_catalog(path: Path | None = None) -> Path:
    """Cria ou atualiza o catálogo. Recusa recriar um catálogo sumido quando já há arquivos de livros na pasta."""
    from alembic import command
    from alembic.script import ScriptDirectory

    folder = path.parent if path is not None else get_library_dir()
    path = path or get_catalog_path()
    files = folder / "arquivos"
    if not path.is_file() and files.is_dir() and any(files.iterdir()):
        raise LibraryUnavailable("O catálogo sumiu, mas há livros na pasta. Restaure uma cópia do catalogo.db.")
    config = alembic_config(path)
    if path.is_file():
        revision = current_revision(path)
        if revision == ScriptDirectory.from_config(config).get_current_head():
            return path
        if revision is not None:
            from app.library.backup import create_catalog_backup

            create_catalog_backup(path, label="pre-migracao")
    command.upgrade(config, "head")
    connection = sqlite3.connect(path)
    try:
        connection.execute("PRAGMA journal_mode=WAL")
    finally:
        connection.close()
    return path


@lru_cache(maxsize=8)
def _engine_for(path: Path) -> Engine:
    return create_sqlite_engine(path)


def get_library_engine() -> Engine:
    try:
        path = get_catalog_path()
    except (StorageError, OSError) as error:
        raise LibraryUnavailable(str(error)) from error
    if not path.is_file():
        raise LibraryUnavailable("O catálogo não foi encontrado.")
    return _engine_for(path)


def start_library() -> None:
    """Partida do servidor: catálogo em dia, vocabulário inicial e limpeza. Falha aqui não derruba o Leitorum."""
    from app.library.catalog import purge_contacts
    from app.library.terms import sync_seed

    ensure_catalog()
    with Session(get_library_engine()) as session:
        sync_seed(session)
        purge_contacts(session)
        session.commit()


def daily_maintenance() -> None:
    from app.library.backup import run_weekly_backup_if_due
    from app.library.catalog import purge_contacts

    run_weekly_backup_if_due(get_catalog_path())
    with Session(get_library_engine()) as session:
        purge_contacts(session)
        session.commit()


def reset_library_engines() -> None:
    """Fecha os engines em cache (testes e restauração)."""
    _engine_for.cache_clear()


def get_library_session() -> Iterator[Session]:
    if not is_library_enabled():
        raise HTTPException(404, detail="Não encontrado.")
    try:
        engine = get_library_engine()
    except LibraryUnavailable as error:
        logger.warning("Biblioteca indisponível: %s", error)
        raise HTTPException(503, detail=UNAVAILABLE) from error
    with Session(engine, expire_on_commit=False) as session:
        yield session


def get_page_session() -> Iterator[Session | None]:
    """Para as páginas HTML: ``None`` quando a biblioteca está desligada ou indisponível, sem resposta em JSON."""
    try:
        engine = get_library_engine() if is_library_enabled() else None
    except LibraryUnavailable as error:
        logger.warning("Biblioteca indisponível: %s", error)
        engine = None
    if engine is None:
        yield None
        return
    with Session(engine, expire_on_commit=False) as session:
        yield session


LibrarySession = Annotated[Session, Depends(get_library_session)]
PageSession = Annotated[Session | None, Depends(get_page_session)]



