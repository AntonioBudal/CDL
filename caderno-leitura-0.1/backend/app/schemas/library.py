"""Contratos da biblioteca pública (spec 130)."""
from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.library.collector.settings import CollectorSettings

Language = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})?$")]
Role = Literal["autor", "tradutor", "organizador", "ilustrador", "prefaciador"]
TermKind = Literal["categoria", "tema", "epoca", "lugar", "genero"]
HttpUrl = Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000, pattern=r"^(https?://\S+)?$")]
Year = Annotated[int, Field(ge=-3000, le=2200)]
LabelText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class In(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LibraryState(BaseModel):
    enabled: bool
    available: bool


class PersonOut(BaseModel):
    id: int
    name: str
    role: Role
    birth_year: int | None
    death_year: int | None
    is_anonymous: bool


class TermRef(BaseModel):
    kind: str
    slug: str
    label: str


class WorkCard(BaseModel):
    id: int
    slug: str
    title: str
    subtitle: str
    authors: list[str]
    language: str
    year: int | None
    pages: int | None
    cover: str  # sem o tamanho: a tela acrescenta -240.webp ou -600.webp


class FacetOptionOut(BaseModel):
    value: str
    label: str
    count: int
    parent: str | None = None


class SuggestionOut(TermRef):
    count: int


class WorkListOut(BaseModel):
    total: int
    page: int
    pages: int
    items: list[WorkCard]
    facets: dict[str, list[FacetOptionOut]]
    selected: dict[str, list[FacetOptionOut]]
    suggestions: list[SuggestionOut]


class FileOut(BaseModel):
    url: str
    size: int
    pages: int | None
    is_generated: bool


class RightsOut(BaseModel):
    basis: str
    license_code: str
    license_url: str
    reviewed: bool


class WorkOut(WorkCard):
    original_title: str
    description: str
    people: list[PersonOut]
    terms: list[TermRef]
    file: FileOut | None
    rights: RightsOut
    source_name: str
    source_url: str
    published_at: datetime | None
    editions: list[WorkCard]
    similar: list[WorkCard]
    has_text: bool = False


class ReadingPlace(BaseModel):
    unit: int  # primeiro trecho da parte
    letters: int  # letras antes dela


class ReadingTitle(BaseModel):
    title: str
    depth: int
    anchor: str
    part: int
    unit: int


class ReadingChapter(BaseModel):
    """Capítulo do livro (spec 138): menos do que o sumário, que tem todos os títulos."""
    title: str
    anchor: str
    part: int
    unit: int


class ReadingIndexOut(BaseModel):
    parts: list[ReadingPlace]
    units: int
    letters: int
    toc: list[ReadingTitle]
    chapters: list[ReadingChapter]


class ReadingPartOut(BaseModel):
    html: str


class ShortcutOut(BaseModel):
    slug: str
    label: str
    filters: dict[str, list[str]]


class CategoryOut(BaseModel):
    slug: str
    label: str
    count: int
    children: list[CategoryOut] = []


class HomeOut(BaseModel):
    total: int
    categories: list[CategoryOut]
    themes: list[SuggestionOut]
    shortcuts: list[ShortcutOut]
    recent: list[WorkCard]


class TermOut(TermRef):
    count: int
    synonyms: list[str]
    parent: TermRef | None
    children: list[SuggestionOut]
    related: list[SuggestionOut]


class RemovalRequestIn(In):
    work_id: Annotated[int, Field(gt=0)]
    reason: Literal["direitos", "dados_errados", "arquivo_ruim", "outro"]
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=2000)]
    contact: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] = ""


# ------------------------------------------------------------------------------------------------ administração

class PersonIn(In):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    role: Role = "autor"
    birth_year: Year | None = None
    death_year: Year | None = None
    aliases: Annotated[str, StringConstraints(max_length=1000)] = ""
    is_anonymous: bool = False


class WorkIn(In):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
    subtitle: Annotated[str, StringConstraints(max_length=500)] = ""
    original_title: Annotated[str, StringConstraints(max_length=500)] = ""
    language: Language
    year: Year | None = None
    description: Annotated[str, StringConstraints(max_length=5000)] = ""
    group_key: Annotated[str, StringConstraints(max_length=200)] = ""
    license_code: Annotated[str, StringConstraints(max_length=24)] = ""
    license_url: HttpUrl = ""
    source_name: Annotated[str, StringConstraints(max_length=200)] = ""
    source_url: HttpUrl = ""
    people: Annotated[list[PersonIn], Field(max_length=30)] = []
    term_ids: Annotated[list[int], Field(max_length=60)] = []


class RightsCheck(BaseModel):
    status: str
    basis: str
    reasons: list[str]


class AdminWorkRow(BaseModel):
    id: int
    title: str
    authors: list[str]
    language: str
    status: str
    status_reason: str
    downloads: int
    updated_at: datetime


class AdminWorkList(BaseModel):
    total: int
    items: list[AdminWorkRow]


class AdminTermRef(TermRef):
    id: int


class AdminWorkOut(AdminWorkRow):
    slug: str
    subtitle: str
    original_title: str
    year: int | None
    description: str
    group_key: str
    license_code: str
    license_url: str
    source_name: str
    source_url: str
    people: list[PersonIn]
    terms: list[AdminTermRef]
    file: FileOut | None
    file_missing: bool
    file_warnings: str
    rights: RightsCheck
    rights_note: str
    rights_reviewed_by: str
    rights_reviewed_at: datetime | None


class PublishIn(In):
    justification: Annotated[str, StringConstraints(max_length=2000)] = ""


class WithdrawIn(In):
    reason: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]


class LabelsIn(In):
    names: dict[Language, LabelText]
    synonyms: dict[Language, Annotated[list[LabelText], Field(max_length=60)]] = {}


class TermIn(LabelsIn):
    kind: TermKind
    parent_id: int | None = None
    related_ids: Annotated[list[int], Field(max_length=30)] = []


class TermUpdate(LabelsIn):
    parent_id: int | None = None
    related_ids: Annotated[list[int], Field(max_length=30)] = []
    is_active: bool = True


class MergeIn(In):
    target_id: Annotated[int, Field(gt=0)]


class AdminTermOut(BaseModel):
    id: int
    kind: str
    slug: str
    label: str
    names: dict[str, str]
    synonyms: dict[str, list[str]]
    parent_id: int | None
    related_ids: list[int]
    is_active: bool
    count: int


class RemovalRequestOut(BaseModel):
    id: int
    work_id: int
    work_title: str
    work_status: str
    reason: str
    message: str
    contact: str
    created_at: datetime
    closed_at: datetime | None
    outcome: str
    outcome_note: str


class CloseRequestIn(In):
    outcome: Literal["retirado", "corrigido", "recusado"]
    note: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=1000)]


class LibrarySummary(BaseModel):
    by_status: dict[str, int]
    files: int
    used_bytes: int
    max_bytes: int
    free_bytes: int
    open_requests: int
    missing_files: list[int]


# ------------------------------------------------------------------------------------------------ coletor (spec 131)

class CollectRunOut(BaseModel):
    kind: str
    started_at: datetime
    finished_at: datetime | None
    running: bool
    outcome: str
    report: dict


class CollectProblem(BaseModel):
    title: str
    stage: str
    reason: str


class CollectorOut(BaseModel):
    settings: CollectorSettings
    blocked: bool
    blocked_reason: str
    not_before: datetime | None
    goals: dict[str, int]
    week_published: dict[str, int]
    week_stages: dict[str, int]
    total_stages: dict[str, int]
    waiting_approval: int
    problems: list[CollectProblem]
    last_run: CollectRunOut | None
    simulation: CollectRunOut | None


class SubjectQueueRow(BaseModel):
    scheme: str
    value: str
    books: int


class SubjectDecisionIn(In):
    scheme: Literal["lcc", "lcsh", "estante"]
    value: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
    term_ids: Annotated[list[Annotated[int, Field(gt=0)]], Field(max_length=10)] = []


class SubjectDecisionOut(BaseModel):
    reclassified: int
    published: int
