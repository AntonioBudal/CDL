"""Cópia do ``catalogo.db`` (FR-017). Os arquivos dos livros ficam fora: a lista exportada diz de onde baixá-los."""
from __future__ import annotations

import csv
import io
import re
import shutil
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_backup_dir, get_secondary_backup_dir
from app.library.models import LibraryFile, Work

KEEP = 8
EVERY = timedelta(days=7)
NAME = re.compile(r"biblioteca-semanal-(\d{8}-\d{6})\.db")


def create_catalog_backup(path: Path, *, label: str = "semanal", now: datetime | None = None) -> Path:
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%d-%H%M%S")
    target = get_backup_dir() / f"biblioteca-{label}-{stamp}.db"
    partial = target.with_suffix(".parte")
    source = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        copy = sqlite3.connect(partial)
        try:
            source.backup(copy)
            copy.execute("PRAGMA journal_mode=DELETE")
            if copy.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise RuntimeError("A cópia do catálogo não passou na verificação de integridade.")
        finally:
            copy.close()
        partial.replace(target)
    finally:
        source.close()
        partial.unlink(missing_ok=True)
    return target


def _weekly(folder: Path) -> list[Path]:
    return sorted(p for p in folder.glob("biblioteca-semanal-*.db") if NAME.fullmatch(p.name))


def run_weekly_backup_if_due(path: Path, now: datetime | None = None) -> Path | None:
    now = now or datetime.now(UTC)
    existing = _weekly(get_backup_dir())
    if existing:
        last = datetime.strptime(NAME.fullmatch(existing[-1].name)[1], "%Y%m%d-%H%M%S").replace(tzinfo=UTC)
        if now - last < EVERY:
            return None
    target = create_catalog_backup(path, now=now)
    folders = [target.parent]
    if (second := get_secondary_backup_dir()) is not None:
        shutil.copy2(target, second / target.name)
        folders.append(second)
    for folder in folders:
        for old in _weekly(folder)[:-KEEP]:
            old.unlink()
    return target


def file_list_csv(session: Session) -> str:
    """Fonte e SHA-256 de cada arquivo, para refazer a pasta de livros em caso de perda do HD."""
    output = io.StringIO()
    writer = csv.writer(output, delimiter=";", lineterminator="\r\n")
    writer.writerow(["id", "titulo", "estado", "fonte", "codigo_na_fonte", "endereco", "sha256", "bytes", "gerado"])
    rows = session.execute(select(Work, LibraryFile).join(LibraryFile).order_by(Work.id))
    for work, file in rows:
        cells = [work.id, work.title, work.status, work.source_name or work.source, work.source_id or "",
                 work.source_url, file.sha256, file.size, "sim" if file.is_generated else "nao"]
        # Uma célula que começa com sinal de fórmula seria executada pela planilha.
        writer.writerow([f"'{c}" if isinstance(c, str) and c[:1] in "=+-@\t\r" and c else c for c in cells])
    return "\ufeff" + output.getvalue()
