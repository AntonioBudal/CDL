"""Arquivos dos livros. ``FileStore`` é a interface; o disco é a implementação de hoje e o R2 pode ser a próxima."""
from __future__ import annotations

import hashlib
import os
import re
import tempfile
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_storage_free_margin_bytes
from app.library.config import get_library_dir, get_library_max_bytes, get_library_max_file_bytes
from app.library.covers.store import covers_bytes
from app.library.models import LibraryFile
from app.library.reading import reading_bytes
from app.services.media_quota import disk_free, human_bytes

SHA256 = re.compile(r"[0-9a-f]{64}")
FORMATS = {"pdf": "application/pdf"}


class LibraryStorageError(RuntimeError):
    """Arquivo recusado por tamanho ou espaço; a mensagem vai para o administrador."""


@dataclass(frozen=True)
class IncomingFile:
    path: Path
    sha256: str
    size: int


class FileStore(Protocol):
    def commit(self, incoming: IncomingFile, extension: str) -> None: ...
    def path_for(self, sha256: str, extension: str) -> Path | None: ...
    def delete(self, sha256: str, extension: str) -> None: ...


class DiskStore:
    def __init__(self, folder: Path) -> None:
        self.root = folder / "arquivos"
        self.incoming = folder / "recebidos"

    def _target(self, sha256: str, extension: str) -> Path:
        if not SHA256.fullmatch(sha256) or extension not in FORMATS:
            raise ValueError("Identificação de arquivo inválida.")
        return self.root / sha256[:2] / sha256[2:4] / f"{sha256}.{extension}"

    def commit(self, incoming: IncomingFile, extension: str) -> None:
        target = self._target(incoming.sha256, extension)
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(incoming.path, target)

    def path_for(self, sha256: str, extension: str) -> Path | None:
        path = self._target(sha256, extension)
        return path if path.is_file() else None

    def delete(self, sha256: str, extension: str) -> None:
        self._target(sha256, extension).unlink(missing_ok=True)


def get_store() -> DiskStore:
    return DiskStore(get_library_dir())


def used_bytes(session: Session) -> int:
    return int(session.scalar(select(func.coalesce(func.sum(LibraryFile.size), 0))) or 0) + covers_bytes() + reading_bytes()


def space_left(session: Session) -> int:
    """Quanto ainda cabe: o menor entre o limite da biblioteca e o disco menos a margem mínima."""
    by_limit = get_library_max_bytes() - used_bytes(session)
    free = disk_free(get_library_dir())
    return by_limit if free is None else min(by_limit, free - get_storage_free_margin_bytes())


@contextmanager
def receive(session: Session, chunks: Iterable[bytes]) -> Iterator[IncomingFile]:
    """Grava num arquivo temporário da própria pasta, conferindo tamanho e espaço enquanto recebe.

    O temporário é apagado ao sair, a menos que ``DiskStore.commit`` o tenha movido.
    """
    limit, room = get_library_max_file_bytes(), space_left(session)
    folder = get_store().incoming
    folder.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(dir=folder, suffix=".parte", delete=False)
    path = Path(handle.name)
    try:
        digest, size = hashlib.sha256(), 0
        with handle:
            for chunk in chunks:
                size += len(chunk)
                if size > limit:
                    raise LibraryStorageError(f"O arquivo passa do limite de {human_bytes(limit)}.")
                if size > room:
                    raise LibraryStorageError("Não há espaço para este arquivo na biblioteca.")
                digest.update(chunk)
                handle.write(chunk)
            handle.flush()
            os.fsync(handle.fileno())
        yield IncomingFile(path, digest.hexdigest(), size)
    finally:
        path.unlink(missing_ok=True)
