"""Validação de PDF (FR-006): recusa o que não abre e avisa sobre conteúdo ativo, que vai para conferência."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


class InvalidPdf(ValueError):
    pass


@dataclass(frozen=True)
class PdfInfo:
    pages: int
    warnings: tuple[str, ...] = ()


def _resolved(value):
    return value.get_object() if hasattr(value, "get_object") else value


def check_pdf(path: Path) -> PdfInfo:
    from pypdf import PdfReader

    with open(path, "rb") as handle:
        if b"%PDF-" not in handle.read(1024):
            raise InvalidPdf("O arquivo não é um PDF.")
    try:
        with open(path, "rb") as handle:
            reader = PdfReader(handle, strict=False)
            if reader.is_encrypted:
                raise InvalidPdf("O PDF tem senha ou proteção.")
            pages = len(reader.pages)
            if pages == 0:
                raise InvalidPdf("O PDF não tem páginas.")
            _ = reader.pages[0].mediabox
            catalog = _resolved(reader.trailer["/Root"])
            names = _resolved(catalog.get("/Names")) or {}
            warnings = []
            if "/JavaScript" in names or "/AA" in catalog or _is_active(catalog.get("/OpenAction")):
                warnings.append("O PDF tem JavaScript ou ações automáticas.")
            if "/EmbeddedFiles" in names:
                warnings.append("O PDF tem arquivos embutidos.")
    except InvalidPdf:
        raise
    except Exception as error:  # noqa: BLE001 — PDF corrompido falha de muitas formas dentro do pypdf
        raise InvalidPdf("O PDF está corrompido ou não pôde ser lido.") from error
    return PdfInfo(pages, tuple(warnings))


def _is_active(action) -> bool:
    action = _resolved(action)
    return isinstance(action, dict) and action.get("/S") in ("/JavaScript", "/Launch", "/SubmitForm", "/ImportData")
