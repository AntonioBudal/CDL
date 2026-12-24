"""O que toda fonte precisa oferecer. OAPEN e Wikisource entram depois com esta mesma interface (FR-003)."""
from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from typing import Protocol

from app.library.catalog import PersonInput
from app.library.rights import CONFERIR, LIVRE, RECUSADO, PersonRights, RightsResult, evaluate_rights

UNNAMED_TRANSLATOR = "Parece tradução, mas a fonte não informa o tradutor."


@dataclass(frozen=True)
class Limits:
    """Boa vizinhança com a fonte (US6)."""

    hosts: frozenset[str]
    pause_seconds: float = 5.0
    max_bytes: int = 200 * 1024 * 1024
    catalog_max_bytes: int = 600 * 1024 * 1024
    catalog_every_days: int = 7


@dataclass
class Candidate:
    source: str
    code: str
    title: str
    language: str
    people: list[PersonInput] = field(default_factory=list)
    subtitle: str = ""
    original_title: str = ""
    year: int | None = None
    # (esquema, valor) exatamente como a fonte informou: lcc, lcsh ou estante.
    subjects: list[tuple[str, str]] = field(default_factory=list)
    downloads: int = 0
    file_url: str = ""
    file_size: int = 0
    page_url: str = ""
    # Motivo para nem tentar (sem licença livre na fonte, só áudio, sem arquivo) e dúvidas que pedem conferência.
    refusal: str = ""
    doubts: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> Candidate:
        return cls(**{**data, "people": [PersonInput(**p) for p in data["people"]],
                      "subjects": [tuple(s) for s in data["subjects"]]})


class AuthorLanguages:
    """Em que língua cada autor escreve, pelos livros sem tradutor da própria fonte.

    Um livro solto em outra língua quase sempre é tradução de alguém que a ficha esqueceu.
    """

    def __init__(self) -> None:
        self._seen: dict[tuple, Counter[str]] = defaultdict(Counter)

    @staticmethod
    def _authors(c: Candidate) -> list[tuple]:
        if c.refusal or c.doubts or any(p.role == "tradutor" for p in c.people):
            return []
        return [(p.name, p.death_year) for p in c.people if p.role == "autor" and not p.is_anonymous]

    def see(self, c: Candidate) -> None:
        for author in self._authors(c):
            self._seen[author][c.language] += 1

    def looks_translated(self, c: Candidate) -> bool:
        for author in self._authors(c):
            language, books = self._seen[author].most_common(1)[0]
            if language != c.language and books >= max(3, 2 * self._seen[author][c.language]):
                return True
        return False


def candidate_rights(candidate: Candidate, today: date) -> RightsResult:
    """A regra é sempre a da spec 130; as dúvidas da fonte só podem piorar o resultado."""
    if candidate.refusal:
        return RightsResult(RECUSADO, "", (candidate.refusal,))
    result = evaluate_rights(
        [PersonRights(p.name, p.role, p.death_year, p.birth_year, p.is_anonymous) for p in candidate.people],
        "", "", today)
    if candidate.doubts and result.status == LIVRE:
        return RightsResult(CONFERIR, "", tuple(candidate.doubts))
    return RightsResult(result.status, result.basis, (*result.reasons, *candidate.doubts)) if candidate.doubts else result


class Connector(Protocol):
    source: str
    name: str
    limits: Limits
    catalog_url: str

    def list_candidates(self, catalog: Path) -> Iterator[Candidate]: ...
