"""Comandos do coletor: ``python -m app.library.collector rodar | simular | reavaliar | estado``."""
from __future__ import annotations

import argparse
import json
import logging
import sys
from logging.handlers import RotatingFileHandler

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.types import utc_now
from app.library.collector.gutenberg import GutenbergConnector
from app.library.collector.pipeline import Collector, reevaluate
from app.library.collector.resources import AlreadyRunning, lower_priority, single_run
from app.library.collector.settings import get_settings, get_source_state
from app.library.config import get_library_dir, is_library_enabled
from app.library.db import ensure_catalog, get_library_engine
from app.library.models import CollectItem, CollectRun


def _state(session: Session) -> dict:
    last = session.scalar(select(CollectRun).order_by(CollectRun.id.desc()).limit(1))
    return {
        "configuracao": get_settings(session).model_dump(),
        "fonte": get_source_state(session, GutenbergConnector.source).model_dump(mode="json"),
        "livros": dict(session.execute(select(CollectItem.stage, func.count()).group_by(CollectItem.stage)).tuples().all()),
        "ultima_execucao": None if last is None else {"tipo": last.kind, "resultado": last.outcome, "relatorio": json.loads(last.report)},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="coletor", description="Coletor da biblioteca do Leitorum")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("rodar", help="coleta os livros da semana")
    run.add_argument("--agendado", action="store_true", help="respeita o horário e a chave da coleta semanal")
    run.add_argument("--codigos", default="", help="números de livros da fonte, separados por vírgula")
    for name, text in (("simular", "mostra o que entraria, sem baixar livros"),
                       ("reavaliar", "olha de novo os livros em conferência"), ("estado", "mostra a situação")):
        commands.add_parser(name, help=text)
    args = parser.parse_args(argv)
    if sys.stdout is not None and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not is_library_enabled():
        print("A biblioteca está desligada.")
        return 2
    codes = [c.strip() for c in args.codigos.split(",") if c.strip()] if args.command == "rodar" else []
    if any(not c.isdigit() for c in codes):
        parser.error("--codigos aceita só números separados por vírgula.")
    folder = get_library_dir() / "coletor"
    try:
        with single_run(folder / "coletor.trava"):
            logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(levelname)s %(message)s", handlers=[
                RotatingFileHandler(folder / "coletor.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")])
            lower_priority()
            ensure_catalog()
            with Session(get_library_engine(), expire_on_commit=False, autoflush=False) as session:
                if args.command == "estado":
                    result = _state(session)
                elif args.command == "reavaliar":
                    result = {"publicados": reevaluate(session, utc_now())}
                else:
                    collector = Collector(session, GutenbergConnector())
                    if args.command == "simular":
                        collector.simulate()
                    elif codes:
                        collector.run_codes(codes)
                    else:
                        collector.run_week(scheduled=args.agendado)
                    result = _state(session)["ultima_execucao"]
                print(json.dumps(result, ensure_ascii=False, indent=2))
    except AlreadyRunning as error:
        print(error)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
