"""Configuração da biblioteca pública: chave geral, pasta e limites (spec 130, FR-001 a FR-003, FR-011 e FR-016)."""
from __future__ import annotations

import os
from pathlib import Path

LIBRARY_DB_NAME = "catalogo.db"

# variável: (padrão, mínimo). Valor inválido impede a partida, como nas cotas do cofre (feature 090-C).
LIBRARY_INT_SETTINGS: dict[str, tuple[int, int]] = {
    "LEITORUM_LIBRARY_MAX_BYTES": (100_000_000_000, 1),
    "LEITORUM_LIBRARY_MAX_FILE_BYTES": (200 * 1024 * 1024, 1),
    "LEITORUM_LIBRARY_HOURLY_BOOKS": (30, 1),
    "LEITORUM_LIBRARY_DAILY_BYTES": (20_000_000_000, 1),
}


def is_library_enabled() -> bool:
    raw = os.environ.get("LEITORUM_LIBRARY", "").strip().lower()
    if raw in ("", "off", "0", "false", "no", "nao", "não"):
        return False
    if raw in ("on", "1", "true", "yes", "sim"):
        return True
    raise ValueError(f"LEITORUM_LIBRARY deve ser on ou off (recebido: {raw!r}).")


def _library_int(name: str) -> int:
    default, minimum = LIBRARY_INT_SETTINGS[name]
    raw = os.environ.get(name, "").strip().replace("_", "")
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"{name} deve ser um número inteiro (recebido: {raw!r}).") from None
    if value < minimum:
        raise ValueError(f"{name} deve ser maior ou igual a {minimum} (recebido: {value}).")
    return value


def get_library_max_bytes() -> int:
    return _library_int("LEITORUM_LIBRARY_MAX_BYTES")


def get_library_max_file_bytes() -> int:
    return _library_int("LEITORUM_LIBRARY_MAX_FILE_BYTES")


def get_library_hourly_books() -> int:
    return _library_int("LEITORUM_LIBRARY_HOURLY_BOOKS")


def get_library_daily_bytes() -> int:
    return _library_int("LEITORUM_LIBRARY_DAILY_BYTES")


def validate_library_settings() -> None:
    is_library_enabled()
    for name in LIBRARY_INT_SETTINGS:
        _library_int(name)


def get_library_dir() -> Path:
    """Pasta da biblioteca: ``LEITORUM_LIBRARY_DIR`` > ``<raiz>/biblioteca`` > ``<pasta do banco>/biblioteca``.

    Com a raiz do HD ativa, o marcador é conferido antes de criar qualquer coisa (``StorageError`` se faltar o disco).
    """
    from app.core.config import _root_subdir, _uses_root, get_database_path

    configured = os.environ.get("LEITORUM_LIBRARY_DIR", "").strip()
    if configured:
        path = Path(configured).expanduser()
        if not path.is_absolute():
            raise ValueError("LEITORUM_LIBRARY_DIR deve ser um caminho absoluto.")
    elif _uses_root(None):
        return _root_subdir("biblioteca")
    else:
        path = get_database_path().parent / "biblioteca"
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve()


def get_catalog_path() -> Path:
    return get_library_dir() / LIBRARY_DB_NAME
