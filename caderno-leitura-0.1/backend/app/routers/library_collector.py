"""Administração do coletor (spec 131, US5). O servidor só lê e configura: quem coleta é outro processo."""
from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from datetime import timedelta
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.types import utc_now
from app.dependencies import AdminUser, DatabaseSession
from app.library.collector import subjects
from app.library.collector.gutenberg import GutenbergConnector
from app.library.collector.pipeline import WAITS_FOR_YOU, reevaluate, week_start
from app.library.collector.selection import group_of, split_slots
from app.library.collector.settings import (
    CollectorSettings, get_settings, get_source_state, save_settings, save_source_state,
)
from app.library.db import LibrarySession
from app.library.models import CollectItem, CollectRun, Term
from app.routers.library_admin import _audit
from app.schemas.library import CollectorOut, CollectRunOut, SubjectDecisionIn, SubjectDecisionOut, SubjectQueueRow

router = APIRouter(prefix="/admin/biblioteca/coletor", tags=["Coletor da biblioteca"])
SOURCE = GutenbergConnector.source
BACKEND = Path(__file__).resolve().parents[2]
# Uma execução sem fim há mais tempo que isto caiu com o computador.
STALE = timedelta(hours=12)


def _run_out(run: CollectRun) -> CollectRunOut:
    return CollectRunOut(kind=run.kind, started_at=run.started_at, finished_at=run.finished_at, outcome=run.outcome,
                         running=run.finished_at is None and utc_now() - run.started_at < STALE, report=json.loads(run.report))


def _last(library: Session, *kinds: str) -> CollectRunOut | None:
    query = select(CollectRun).order_by(CollectRun.id.desc()).limit(1)
    run = library.scalar(query.where(CollectRun.kind.in_(kinds)) if kinds else query)
    return _run_out(run) if run else None


def _state(library: Session) -> CollectorOut:
    settings, source = get_settings(library), get_source_state(library, SOURCE)
    start = week_start(utc_now())
    week: Counter[str] = Counter()
    stages: Counter[str] = Counter()
    for language, stage in library.execute(
        select(CollectItem.language, CollectItem.stage).where(CollectItem.finished_at >= start)).tuples():
        stages[stage] += 1
        if stage == "publicada":
            week[group_of(language, settings.weights)] += 1
    problems = library.scalars(select(CollectItem).where(
        CollectItem.stage.in_(("recusada", "falhou")), CollectItem.reason != "").order_by(CollectItem.id.desc()).limit(30))
    return CollectorOut(
        settings=settings, blocked=source.blocked, blocked_reason=source.reason,
        not_before=source.not_before if source.waiting() else None,
        goals=split_slots(settings.weekly_goal, settings.weights, {g: settings.weekly_goal for g in settings.weights}),
        week_published=dict(week), week_stages=dict(stages),
        total_stages=dict(library.execute(select(CollectItem.stage, func.count()).group_by(CollectItem.stage)).tuples().all()),
        waiting_approval=library.scalar(select(func.count()).select_from(CollectItem).where(
            CollectItem.stage == "conferencia", CollectItem.reason == WAITS_FOR_YOU)) or 0,
        problems=[{"title": i.title, "stage": i.stage, "reason": i.reason} for i in problems],
        last_run=_last(library, "coleta", "pedido"), simulation=_last(library, "simulacao"),
    )


@router.get("", response_model=CollectorOut, summary="Andamento e configuração")
def read_collector(library: LibrarySession, admin: AdminUser) -> CollectorOut:
    return _state(library)


@router.put("/configuracao", response_model=CollectorOut, summary="Mudar meta, pesos, horário e chaves")
def update_collector(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, payload: CollectorSettings
) -> CollectorOut:
    if payload.start_hour >= payload.end_hour:
        raise HTTPException(422, detail="O fim do horário precisa ser depois do começo.")
    turned_on = payload.auto_publish and not get_settings(library).auto_publish
    save_settings(library, payload)
    library.commit()
    published = reevaluate(library, utc_now()) if turned_on else 0
    _audit(session, request, admin, "biblioteca_coletor_configurado", semanal=payload.weekly_enabled,
           publicacao_automatica=payload.auto_publish, publicados=published)
    return _state(library)


@router.post("/religar", response_model=CollectorOut, summary="Religar a fonte depois de um bloqueio")
def unblock_source(library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request) -> CollectorOut:
    source = get_source_state(library, SOURCE)
    source.blocked, source.reason, source.not_before = False, "", None
    save_source_state(library, SOURCE, source)
    library.commit()
    _audit(session, request, admin, "biblioteca_coletor_religado")
    return _state(library)


def start_simulation() -> None:
    subprocess.Popen(
        [sys.executable, "-m", "app.library.collector", "simular"], cwd=BACKEND, stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000 if sys.platform == "win32" else 0)


@router.post("/simular", status_code=status.HTTP_202_ACCEPTED, summary="Simular a semana sem baixar livros")
def simulate(library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request) -> dict[str, str]:
    if (last := _last(library)) is not None and last.running:
        raise HTTPException(409, detail="O coletor já está rodando. Espere terminar.")
    library.commit()
    start_simulation()
    _audit(session, request, admin, "biblioteca_coletor_simulado")
    return {"detail": "A simulação começou. Ela leva cerca de um minuto; na primeira vez da semana, alguns minutos."}


@router.get("/assuntos", response_model=list[SubjectQueueRow], summary="Assuntos sem correspondência")
def subject_queue(library: LibrarySession, admin: AdminUser) -> list[SubjectQueueRow]:
    return [SubjectQueueRow(scheme=s, value=v, books=n) for s, v, n in subjects.queue(library)]


@router.post("/assuntos", response_model=SubjectDecisionOut, summary="Decidir para onde vai um assunto")
def decide_subject(
    library: LibrarySession, session: DatabaseSession, admin: AdminUser, request: Request, payload: SubjectDecisionIn
) -> SubjectDecisionOut:
    known = set(library.scalars(select(Term.id).where(Term.id.in_(payload.term_ids), Term.kind != "atalho")))
    if known != set(payload.term_ids):
        raise HTTPException(422, detail="Termo não encontrado.")
    changed = subjects.decide(library, payload.scheme, payload.value, payload.term_ids)
    library.commit()
    published = reevaluate(library, utc_now(), changed)
    _audit(session, request, admin, "biblioteca_assunto_mapeado", livros=len(changed), publicados=published)
    return SubjectDecisionOut(reclassified=len(changed), published=published)
