"""Configuração do coletor, guardada no ``catalogo.db`` e ajustada pela administração."""
from __future__ import annotations

import json
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy.orm import Session

from app.db.types import utc_now
from app.library.models import CollectSetting

OTHERS = "outras"
MIN_PAUSE = 5


class CollectorSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Desligado até o usuário aprovar o piloto: sem isto, só roda o que for pedido por comando.
    weekly_enabled: bool = False
    auto_publish: bool = False
    weekly_goal: int = Field(100, ge=1, le=1000)
    weights: dict[str, int] = {"pt": 30, "en": 25, "es": 15, "fr": 15, "it": 5, "de": 5, OTHERS: 5}
    start_hour: int = Field(2, ge=0, le=23)
    end_hour: int = Field(6, ge=1, le=24)
    pause_seconds: int = Field(MIN_PAUSE, ge=MIN_PAUSE, le=600)
    # Livros com dúvida de direitos trazidos por semana para o administrador decidir.
    review_quota: int = Field(5, ge=0, le=100)
    min_free_memory_mb: int = Field(1536, ge=256, le=65536)

    @field_validator("weights")
    @classmethod
    def _valid_weights(cls, value: dict[str, int]) -> dict[str, int]:
        if not value or any(not k.isascii() or not 2 <= len(k) <= 12 or not 0 <= v <= 1000 for k, v in value.items()):
            raise ValueError("Pesos inválidos.")
        if sum(value.values()) <= 0:
            raise ValueError("Pelo menos uma língua precisa de peso maior que zero.")
        return {k.lower(): v for k, v in value.items()}


class SourceState(BaseModel):
    """Situação da fonte: parada por 403 até o administrador religar, ou em espera por 429."""

    blocked: bool = False
    reason: str = ""
    not_before: datetime | None = None
    catalog_checked_at: datetime | None = None
    catalog_etag: str = ""
    catalog_modified: str = ""

    def waiting(self) -> bool:
        return self.not_before is not None and self.not_before > utc_now()


def _read(session: Session, key: str) -> dict:
    row = session.get(CollectSetting, key)
    return json.loads(row.value) if row else {}


def _write(session: Session, key: str, value: BaseModel) -> None:
    row = session.get(CollectSetting, key) or CollectSetting(key=key, value="")
    row.value = value.model_dump_json()
    session.add(row)
    session.flush()


def get_settings(session: Session) -> CollectorSettings:
    return CollectorSettings(**_read(session, "geral"))


def save_settings(session: Session, value: CollectorSettings) -> None:
    _write(session, "geral", value)


def get_source_state(session: Session, source: str) -> SourceState:
    return SourceState(**_read(session, f"fonte:{source}"))


def save_source_state(session: Session, source: str, value: SourceState) -> None:
    _write(session, f"fonte:{source}", value)
