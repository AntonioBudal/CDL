"""Guarda as capas prontas (spec 134). A pasta pode ser apagada: as imagens são refeitas na próxima visita."""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
from dataclasses import astuple
from pathlib import Path
from threading import Lock

from app.library.config import get_library_dir
from app.library.covers.draw import CoverData, draw_cover
from app.library.covers.palette import AREAS, DEFAULT_AREA, effective_year
from app.library.models import Work

# Suba ao mudar o desenho: todas as capas ganham endereço novo e são refeitas.
VERSION = 1
QUALITY = {240: 80, 600: 82}
KEY = re.compile(r"[0-9a-f]{16}")
logger = logging.getLogger(__name__)
_lock = Lock()  # uma capa por vez: a máquina tem pouca memória


def cover_data(work: Work) -> CoverData:
    people = [c.person for c in work.contributions if c.role == "autor"] or [
        c.person for c in work.contributions if c.role == "organizador"]
    first = people[0] if people else None
    slugs = {link.term.slug for link in work.term_links if link.kind == "categoria"}
    return CoverData(
        title=work.title, author=", ".join(p.name for p in people),
        area=next((a for a in AREAS if a in slugs), DEFAULT_AREA), language=work.language,
        year=effective_year(work.year, first.birth_year if first else None, first.death_year if first else None),
        pages=next((f.pages for f in work.files if f.pages), None),
    )


def cover_key(data: CoverData) -> str:
    return hashlib.sha256(json.dumps([VERSION, *astuple(data)], ensure_ascii=False).encode()).hexdigest()[:16]


def cover_url(work: Work) -> str:
    """Endereço sem o tamanho; a tela acrescenta ``-240.webp`` ou ``-600.webp``."""
    return f"/api/biblioteca/obras/{work.id}/capa/{cover_key(cover_data(work))}"


def covers_dir() -> Path:
    return get_library_dir() / "capas"


def covers_bytes() -> int:
    try:
        with os.scandir(covers_dir()) as entries:
            return sum(e.stat().st_size for e in entries if e.is_file())
    except FileNotFoundError:
        return 0


def cover_file(work: Work, width: int) -> Path | None:
    """Arquivo da capa atual, desenhado se faltar. ``None`` se o desenho falhar: a página segue sem a imagem."""
    data = cover_data(work)
    key, folder = cover_key(data), covers_dir()
    target = folder / f"{work.id}-{key}-{width}.webp"
    if target.is_file():
        return target
    partial = target.with_suffix(".parte")
    try:
        with _lock:
            if target.is_file():
                return target
            folder.mkdir(parents=True, exist_ok=True)
            draw_cover(data, width).save(partial, "WEBP", quality=QUALITY[width], method=4)
            os.replace(partial, target)
            for old in folder.glob(f"{work.id}-*.webp"):
                if key not in old.name:
                    old.unlink(missing_ok=True)
        return target
    except Exception:
        logger.exception("Falha ao desenhar a capa da obra %s", work.id)
        partial.unlink(missing_ok=True)
        return None
