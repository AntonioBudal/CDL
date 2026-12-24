"""Tabelas do ``catalogo.db``. Nada aqui se relaciona com as tabelas do acervo pessoal."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, MetaData, String, Text, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.types import UTCDateTime, utc_now

STATUSES = ("rascunho", "conferencia", "publicada", "retirada")
ROLES = ("autor", "tradutor", "organizador", "ilustrador", "prefaciador")
TERM_KINDS = ("categoria", "tema", "epoca", "lugar", "genero", "atalho")


class LibraryBase(DeclarativeBase):
    metadata = MetaData(naming_convention=Base.metadata.naming_convention)


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN ({', '.join(repr(v) for v in values)})"


class Work(LibraryBase):
    """Uma edição numa língua. ``group_key`` une edições e traduções da mesma obra."""

    __tablename__ = "works"
    __table_args__ = (
        CheckConstraint("length(trim(title)) > 0", name="title_not_blank"),
        CheckConstraint(_in("status", STATUSES), name="status_valid"),
        Index("ix_works_status_published", "status", "published_at"),
        Index("ix_works_status_language", "status", "language"),
        Index("ix_works_group_key", "group_key"),
        Index("uq_works_source", "source", "source_id", unique=True, sqlite_where=text("source_id IS NOT NULL")),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    subtitle: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    original_title: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    language: Mapped[str] = mapped_column(String(12), nullable=False)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    description: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    group_key: Mapped[str | None] = mapped_column(String(160), nullable=True)
    status: Mapped[str] = mapped_column(
        String(16), default="rascunho", server_default=text("'rascunho'"), nullable=False
    )
    status_reason: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    # Direitos: base calculada por rights.py; justificativa só quando o administrador publica depois de conferir.
    rights_basis: Mapped[str] = mapped_column(String(24), default="", server_default=text("''"), nullable=False)
    license_code: Mapped[str] = mapped_column(String(24), default="", server_default=text("''"), nullable=False)
    license_url: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    rights_note: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    rights_reviewed_by: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    rights_reviewed_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    source: Mapped[str] = mapped_column(String(40), default="manual", server_default=text("'manual'"), nullable=False)
    source_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    source_name: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    source_url: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    downloads: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )
    published_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)

    contributions: Mapped[list[Contribution]] = relationship(
        back_populates="work", cascade="all, delete-orphan", order_by="(Contribution.position, Contribution.id)"
    )
    files: Mapped[list[LibraryFile]] = relationship(
        back_populates="work", cascade="all, delete-orphan", order_by="LibraryFile.id"
    )
    term_links: Mapped[list[WorkTerm]] = relationship(back_populates="work", cascade="all, delete-orphan")
    subjects: Mapped[list[WorkSubject]] = relationship(back_populates="work", cascade="all, delete-orphan")


class Person(LibraryBase):
    __tablename__ = "people"
    __table_args__ = (
        CheckConstraint("length(trim(name)) > 0", name="name_not_blank"),
        Index("ix_people_normalized_name", "normalized_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_name: Mapped[str] = mapped_column(Text, nullable=False)
    aliases: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    birth_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    death_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_anonymous: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"), nullable=False)


class Contribution(LibraryBase):
    __tablename__ = "work_people"
    __table_args__ = (
        CheckConstraint(_in("role", ROLES), name="role_valid"),
        Index("uq_work_people_work_person_role", "work_id", "person_id", "role", unique=True),
        Index("ix_work_people_person_role", "person_id", "role"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    work_id: Mapped[int] = mapped_column(ForeignKey("works.id", ondelete="CASCADE"), nullable=False)
    person_id: Mapped[int] = mapped_column(ForeignKey("people.id", ondelete="RESTRICT"), nullable=False)
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"), nullable=False)

    work: Mapped[Work] = relationship(back_populates="contributions")
    person: Mapped[Person] = relationship()


class Term(LibraryBase):
    __tablename__ = "terms"
    __table_args__ = (
        CheckConstraint(_in("kind", TERM_KINDS), name="kind_valid"),
        Index("uq_terms_kind_slug", "kind", "slug", unique=True),
        Index("ix_terms_parent_id", "parent_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(12), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    # Termo que veio do vocabulário inicial; o arquivo só acrescenta chaves novas e nunca desfaz edições.
    seed_key: Mapped[str | None] = mapped_column(String(140), unique=True, nullable=True)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("terms.id", ondelete="RESTRICT"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"), nullable=False)
    merged_into_id: Mapped[int | None] = mapped_column(ForeignKey("terms.id", ondelete="SET NULL"), nullable=True)
    position: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"), nullable=False)
    # Só nos atalhos: filtros em JSON, por exemplo {"categoria": ["historia"], "epoca": ["idade-media"]}.
    shortcut: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)

    labels: Mapped[list[TermLabel]] = relationship(
        back_populates="term", cascade="all, delete-orphan", order_by="TermLabel.id"
    )


class TermLabel(LibraryBase):
    __tablename__ = "term_labels"
    __table_args__ = (
        CheckConstraint("length(trim(label)) > 0", name="label_not_blank"),
        Index("ix_term_labels_normalized", "normalized"),
        Index("uq_term_labels_term_lang_normalized", "term_id", "lang", "normalized", unique=True),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    term_id: Mapped[int] = mapped_column(ForeignKey("terms.id", ondelete="CASCADE"), nullable=False)
    lang: Mapped[str] = mapped_column(String(12), nullable=False)
    label: Mapped[str] = mapped_column(Text, nullable=False)
    normalized: Mapped[str] = mapped_column(Text, nullable=False)
    is_preferred: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"), nullable=False)

    term: Mapped[Term] = relationship(back_populates="labels")


class TermRelation(LibraryBase):
    """Temas relacionados; gravado nos dois sentidos."""

    __tablename__ = "term_relations"

    term_id: Mapped[int] = mapped_column(ForeignKey("terms.id", ondelete="CASCADE"), primary_key=True)
    related_id: Mapped[int] = mapped_column(ForeignKey("terms.id", ondelete="CASCADE"), primary_key=True)


class WorkTerm(LibraryBase):
    """Classificação. Os ancestrais entram com ``is_direct = 0``, para Portugal incluir Lisboa sem recursão."""

    __tablename__ = "work_terms"
    __table_args__ = (Index("ix_work_terms_kind_work_term", "kind", "work_id", "term_id"),)

    term_id: Mapped[int] = mapped_column(ForeignKey("terms.id", ondelete="CASCADE"), primary_key=True)
    work_id: Mapped[int] = mapped_column(ForeignKey("works.id", ondelete="CASCADE"), primary_key=True)
    kind: Mapped[str] = mapped_column(String(12), nullable=False)
    is_direct: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("1"), nullable=False)
    origin: Mapped[str] = mapped_column(String(8), default="manual", server_default=text("'manual'"), nullable=False)

    work: Mapped[Work] = relationship(back_populates="term_links")
    term: Mapped[Term] = relationship()


class WorkSubject(LibraryBase):
    """Assunto exatamente como a fonte informou, para reclassificar sem baixar de novo."""

    __tablename__ = "work_subjects"
    __table_args__ = (Index("ix_work_subjects_scheme_value", "scheme", "value"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    work_id: Mapped[int] = mapped_column(ForeignKey("works.id", ondelete="CASCADE"), index=True, nullable=False)
    scheme: Mapped[str] = mapped_column(String(16), nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)

    work: Mapped[Work] = relationship(back_populates="subjects")


class LibraryFile(LibraryBase):
    __tablename__ = "files"
    __table_args__ = (
        CheckConstraint("size > 0", name="size_positive"),
        Index("uq_files_sha256", "sha256", unique=True),
        Index("ix_files_work_id", "work_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    work_id: Mapped[int] = mapped_column(ForeignKey("works.id", ondelete="CASCADE"), nullable=False)
    format: Mapped[str] = mapped_column(String(8), nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    size: Mapped[int] = mapped_column(Integer, nullable=False)
    pages: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_generated: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"), nullable=False)
    warnings: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )

    work: Mapped[Work] = relationship(back_populates="files")


class RemovalRequest(LibraryBase):
    __tablename__ = "removal_requests"
    __table_args__ = (Index("ix_removal_requests_closed_at", "closed_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    work_id: Mapped[int] = mapped_column(ForeignKey("works.id", ondelete="CASCADE"), index=True, nullable=False)
    reason: Mapped[str] = mapped_column(String(24), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    contact: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )
    closed_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    outcome: Mapped[str] = mapped_column(String(16), default="", server_default=text("''"), nullable=False)
    outcome_note: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)

    work: Mapped[Work] = relationship()


# ------------------------------------------------------------------------------------------------ coletor (spec 131)

COLLECT_STAGES = ("candidata", "baixada", "limpa", "convertida", "classificada",
                  "publicada", "conferencia", "recusada", "falhou")


class CollectItem(LibraryBase):
    """Um livro da fonte. Cada etapa é gravada, para continuar de onde parou; o registro nunca é apagado."""

    __tablename__ = "coleta_item"
    __table_args__ = (
        CheckConstraint(_in("stage", COLLECT_STAGES), name="stage_valid"),
        Index("uq_coleta_item_source_code", "source", "code", unique=True),
        Index("ix_coleta_item_stage_finished", "stage", "finished_at"),
        Index("ix_coleta_item_work_id", "work_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(40), nullable=False)
    code: Mapped[str] = mapped_column(String(120), nullable=False)
    stage: Mapped[str] = mapped_column(
        String(16), default="candidata", server_default=text("'candidata'"), nullable=False
    )
    reason: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    # Dúvidas da limpeza e da ficha, em JSON; só um livro sem nenhuma é publicado sozinho.
    alerts: Mapped[str] = mapped_column(Text, default="[]", server_default=text("'[]'"), nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"), nullable=False)
    next_attempt_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(12), nullable=False)
    # A ficha da fonte em JSON, para retomar e reclassificar sem baixar de novo.
    record: Mapped[str] = mapped_column(Text, nullable=False)
    work_id: Mapped[int | None] = mapped_column(ForeignKey("works.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )
    finished_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)


class CollectRun(LibraryBase):
    __tablename__ = "coleta_execucao"
    __table_args__ = (Index("ix_coleta_execucao_started_at", "started_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )
    finished_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    outcome: Mapped[str] = mapped_column(Text, default="", server_default=text("''"), nullable=False)
    # Relatório em JSON, só com números, códigos e motivos: nunca texto de livro.
    report: Mapped[str] = mapped_column(Text, default="{}", server_default=text("'{}'"), nullable=False)


class CollectSetting(LibraryBase):
    __tablename__ = "coleta_config"

    key: Mapped[str] = mapped_column(String(40), primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)


class SubjectMap(LibraryBase):
    """Decisão do administrador sobre um assunto da fonte; vale antes do arquivo inicial."""

    __tablename__ = "mapa_assunto"

    scheme: Mapped[str] = mapped_column(String(16), primary_key=True)
    value: Mapped[str] = mapped_column(Text, primary_key=True)
    # Lista JSON de números de termos; vazia quer dizer "sem importância, não perguntar de novo".
    term_ids: Mapped[str] = mapped_column(Text, default="[]", server_default=text("'[]'"), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now, server_default=text("CURRENT_TIMESTAMP"), nullable=False
    )
