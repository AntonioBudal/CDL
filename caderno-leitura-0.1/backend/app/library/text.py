"""Normalização de texto da biblioteca: comparação sem acento e endereços legíveis."""
from __future__ import annotations

import re
import unicodedata


def normalize(text: str | None) -> str:
    """Minúsculas, sem acentos e com um espaço entre palavras; mantém escritas não latinas."""
    decomposed = unicodedata.normalize("NFKD", text or "")
    plain = "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()
    return " ".join(re.findall(r"[^\W_]+", plain))


def slugify(text: str, fallback: str = "livro", limit: int = 80) -> str:
    ascii_text = normalize(text).encode("ascii", "ignore").decode()
    slug = "-".join(re.findall(r"[a-z0-9]+", ascii_text))
    if len(slug) > limit:
        slug = slug[:limit].rsplit("-", 1)[0]
    return slug or fallback
