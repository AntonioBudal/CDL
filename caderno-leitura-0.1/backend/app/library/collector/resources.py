"""Trava, memória, espaço e prioridade: o coletor nunca disputa a máquina com o treino da IA ou com jogos."""
from __future__ import annotations

import ctypes
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy.orm import Session

from app.library.storage import space_left

MB = 1024 * 1024
MIN_SPACE = 300 * MB
MIN_PHYSICAL = 500 * MB
MIN_WHILE_CONVERTING = 400 * MB


class AlreadyRunning(RuntimeError):
    pass


@contextmanager
def single_run(path: Path) -> Iterator[None]:
    """Trava do sistema operacional: some sozinha se o processo cair."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt

                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise AlreadyRunning("O coletor já está rodando.") from error
        try:
            yield
        finally:
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)


class _MemoryStatus(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
        (name, ctypes.c_ulonglong) for name in (
            "total_physical", "free_physical", "total_commit", "free_commit", "total_virtual", "free_virtual", "extended")]


def _memory() -> _MemoryStatus | None:
    if os.name != "nt":
        return None
    status = _MemoryStatus()
    status.length = ctypes.sizeof(_MemoryStatus)
    return status if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)) else None


def enough_memory(minimum_mb: int) -> bool:
    """Memória comprometível, como no motor de leitura (feature 088), e um piso de RAM física.

    A comprometível diz se a conversão cabe; o piso evita empurrar para o disco o treino ou o jogo que está aberto.
    """
    status = _memory()
    return status is None or (status.free_commit >= minimum_mb * MB and status.free_physical >= MIN_PHYSICAL)


def breathing_room() -> bool:
    """Durante a conversão: o site e o que mais estiver aberto ainda têm memória física para trabalhar?"""
    status = _memory()
    return status is None or status.free_physical >= MIN_WHILE_CONVERTING


def largest_conversion() -> int | None:
    """O máximo, em MB, que um livro pode pedir: metade da memória do computador."""
    status = _memory()
    return None if status is None else status.total_physical // (2 * MB)


def lower_priority() -> None:
    if os.name == "nt":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass(ctypes.c_void_p(kernel.GetCurrentProcess()), 0x4000)  # abaixo do normal
    else:
        os.nice(10)


def folder_bytes(folder: Path) -> int:
    return sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()) if folder.is_dir() else 0


def room_for_book(session: Session, library_dir: Path) -> bool:
    """O limite da biblioteca vale também para o HTML guardado e para os arquivos de trabalho do coletor."""
    extra = folder_bytes(library_dir / "html") + folder_bytes(library_dir / "coletor")
    return space_left(session) - extra > MIN_SPACE
