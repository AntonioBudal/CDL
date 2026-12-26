"""Linha de produção do coletor: escolhe, baixa, limpa, converte, classifica e publica, gravando cada etapa (FR-005).

Nenhuma transação fica aberta durante download ou conversão: o site usa o mesmo ``catalogo.db`` ao mesmo tempo.
"""
from __future__ import annotations

import json
import logging
import os
import shutil
import time
import zipfile
from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import quote

from sqlalchemy import delete, select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, selectinload

from app.db.types import utc_now
from app.library import catalog
from app.library.collector import http, render_pdf, resources, subjects
from app.library.collector.clean import CleanBook, CleanError, clean_package
from app.library.collector.connector import UNNAMED_TRANSLATOR, AuthorLanguages, Candidate, Connector, candidate_rights
from app.library.collector.selection import Choice, burst_corrections, choose, group_of
from app.library.collector.settings import (
    CollectorSettings, get_settings, get_source_state, save_source_state,
)
from app.library.config import get_library_dir
from app.library.covers.store import cover_data
from app.library.models import CollectItem, CollectRun, Contribution, Work
from app.library.pdf_check import PdfInfo, check_pdf
from app.library.reading import ReadingError, prepared_file
from app.library.rights import CONFERIR, LIVRE
from app.library.search import index_work
from app.library.storage import LibraryStorageError, get_store, receive
from app.library.text import normalize

logger = logging.getLogger("leitorum.coletor")
OPEN_STAGES = ("candidata", "baixada", "limpa", "convertida", "classificada")
MAX_ATTEMPTS = 3
KEEP_RUNS = timedelta(days=90)
# Imagens que faltam no pacote e que ainda vale buscar uma a uma: com a pausa de 5 s, no máximo 5 minutos por livro.
MAX_LOOSE_IMAGES = 60
INDEX_VERSION = 5
WAITS_FOR_YOU = "Espera a sua aprovação: a publicação automática está desligada."
KNOWN_DEATH = "livre só a partir de"


class StopRun(Exception):
    """A execução para aqui, sem erro no livro: fonte ocupada, sem espaço, fim do horário ou pausa."""


@dataclass
class Report:
    stages: Counter[str] = field(default_factory=Counter)
    languages: Counter[str] = field(default_factory=Counter)
    reasons: Counter[str] = field(default_factory=Counter)
    seconds: float = 0
    extra: dict = field(default_factory=dict)

    def to_json(self) -> str:
        return json.dumps({"etapas": self.stages, "linguas": self.languages, "motivos": dict(self.reasons.most_common(20)),
                           "segundos": round(self.seconds), **self.extra}, ensure_ascii=False)


def week_start(now: datetime) -> datetime:
    """Segunda-feira, à meia-noite do horário do computador."""
    local = now.astimezone()
    monday = (local - timedelta(days=local.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    return monday.replace(tzinfo=None).astimezone().astimezone(UTC)


def edition_key(title: str, language: str, authors: list[str], translators: list[str]) -> tuple:
    return language, normalize(title), tuple(sorted(map(normalize, authors))), tuple(sorted(map(normalize, translators)))


def _candidate_key(c: Candidate) -> tuple:
    names = {role: [p.name for p in c.people if p.role == role] for role in ("autor", "tradutor")}
    return edition_key(c.title, c.language, names["autor"], names["tradutor"])


def _work_key(work: Work) -> tuple:
    names = {role: [p.name for p in catalog.people_by_role(work, role)] for role in ("autor", "tradutor")}
    return edition_key(work.title, work.language, names["autor"], names["tradutor"])


class Collector:
    def __init__(
        self, session: Session, connector: Connector, *, fetcher: http.Fetcher | None = None,
        render: Callable = render_pdf.render, now: Callable[[], datetime] = utc_now,
        sleep: Callable[[float], None] = time.sleep, memory: Callable[[int], bool] = resources.enough_memory,
    ) -> None:
        self.session, self.connector = session, connector
        self._fetcher, self._render, self._now, self._sleep, self._memory = fetcher, render, now, sleep, memory
        self.library = get_library_dir()
        self.folder = self.library / "coletor" / connector.source
        self.report = Report()

    # ------------------------------------------------------------------------------------------ catálogo da fonte

    @property
    def index_path(self) -> Path:
        return self.folder / "indice.jsonl"

    def _index_is_current(self) -> bool:
        try:
            with open(self.index_path, encoding="utf-8") as handle:
                return json.loads(handle.readline()).get("versao") == INDEX_VERSION
        except (OSError, ValueError):
            return False

    def refresh_catalog(self) -> bool:
        """No máximo uma vez por semana, e só se mudou. Devolve ``True`` se o índice foi refeito."""
        source, limits = self.connector.source, self.connector.limits
        state = get_source_state(self.session, source)
        self.session.commit()
        archive = self.folder / "catalogo.tar.bz2"
        due = state.catalog_checked_at is None or (
            self._now() - state.catalog_checked_at >= timedelta(days=limits.catalog_every_days))
        changed = False
        if due or not archive.is_file():
            known = archive.is_file()
            result = self._download(self.connector.catalog_url, archive, max_bytes=limits.catalog_max_bytes, max_seconds=3600,
                                    etag=state.catalog_etag if known else "", modified=state.catalog_modified if known else "")
            state = get_source_state(self.session, source)
            state.catalog_checked_at, changed = self._now(), result.changed
            if result.changed:
                state.catalog_etag, state.catalog_modified = result.etag, result.modified
            save_source_state(self.session, source, state)
            self.session.commit()
        if changed or not self._index_is_current():
            self._build_index(archive)
            return True
        return False

    def _build_index(self, archive: Path) -> None:
        raw, partial = self.index_path.with_suffix(".bruto"), self.index_path.with_suffix(".parte")
        downloads: dict[int, int] = {}
        count, spoken = 0, AuthorLanguages()
        with open(raw, "w", encoding="utf-8") as output:
            for candidate in self.connector.list_candidates(archive):
                output.write(json.dumps(candidate.to_dict(), ensure_ascii=False) + "\n")
                count += 1
                spoken.see(candidate)
                if candidate.code.isdigit():
                    downloads[int(candidate.code)] = candidate.downloads
        if count == 0:
            raw.unlink()
            raise http.TemporaryError("O catálogo da fonte veio vazio.")
        fixed = burst_corrections(downloads)
        with open(raw, encoding="utf-8") as lines, open(partial, "w", encoding="utf-8") as output:
            output.write(json.dumps({"versao": INDEX_VERSION}) + "\n")
            for line in lines:
                record, changed = json.loads(line), False
                if record["code"].isdigit() and int(record["code"]) in fixed:
                    record["downloads"], changed = fixed[int(record["code"])], True
                if spoken.looks_translated(Candidate.from_dict(record)):
                    record["doubts"], changed = [UNNAMED_TRANSLATOR], True
                if changed:
                    line = json.dumps(record, ensure_ascii=False) + "\n"
                output.write(line)
        os.replace(partial, self.index_path)
        raw.unlink()

    def candidates(self) -> Iterator[Candidate]:
        with open(self.index_path, encoding="utf-8") as handle:
            handle.readline()
            for line in handle:
                yield Candidate.from_dict(json.loads(line))

    def _download(self, url: str, target: Path, **options) -> http.Download:
        """403 bloqueia a fonte até o administrador religar; 429 guarda o prazo pedido."""
        state = get_source_state(self.session, self.connector.source)
        self.session.commit()
        if state.blocked:
            raise StopRun(f"A fonte está parada: {state.reason}")
        if state.not_before and state.not_before > self._now():
            raise StopRun("A fonte pediu para esperar.")
        if self._fetcher is None:
            self._fetcher = http.Fetcher(self.connector.limits)
        try:
            return self._fetcher.download(url, target, **options)
        except http.SourceBlocked as error:
            state.blocked, state.reason = True, str(error)
            save_source_state(self.session, self.connector.source, state)
            self.session.commit()
            raise StopRun(str(error)) from error
        except http.SourceBusy as error:
            state.not_before = error.retry_at
            save_source_state(self.session, self.connector.source, state)
            self.session.commit()
            raise StopRun(str(error)) from error

    # ------------------------------------------------------------------------------------------ escolha

    def _done_this_week(self, settings: CollectorSettings) -> tuple[Counter[str], int, int]:
        """Feitos ou em andamento por língua, dúvidas de direitos trazidas e total de tentativas da semana."""
        start = week_start(self._now())
        done, reviews, tried = Counter(), 0, 0
        for item in self.session.scalars(select(CollectItem).where(CollectItem.source == self.connector.source)):
            created = item.created_at >= start
            tried += created
            review = json.loads(item.record).get("review", False)
            reviews += created and review
            finished = item.finished_at is not None and item.finished_at >= start
            counts = item.stage in OPEN_STAGES or (finished and (
                item.stage == "publicada" or (item.stage == "conferencia" and not settings.auto_publish)))
            if counts and not review:
                done[group_of(item.language, settings.weights)] += 1
        return done, reviews, tried

    def plan(self, settings: CollectorSettings, *, totals: bool = False) -> tuple[list[Candidate], dict]:
        """Os livros que entram agora: os livres pela meta e, até a cota, os que têm dúvida de direitos."""
        done, reviews, tried = self._done_this_week(settings)
        known = set(self.session.scalars(select(CollectItem.code).where(CollectItem.source == self.connector.source)))
        existing = {_work_key(w) for w in self.session.scalars(
            select(Work).options(selectinload(Work.contributions).selectinload(Contribution.person)))}
        counts = subjects.theme_counts(self.session)
        classifier = subjects.Classifier(self.session)
        self.session.commit()
        today = self._now().astimezone().date()
        best: dict[tuple, Choice] = {}
        doubtful: dict[tuple, tuple[int, str]] = {}
        free, waiting, refused, repeated = Counter(), Counter(), Counter(), 0
        for c in self.candidates():
            rights = candidate_rights(c, today)
            if rights.status == LIVRE:
                free[c.language] += 1
            elif rights.status == CONFERIR:
                waiting[c.language] += 1
            else:
                refused[c.refusal] += 1
                continue
            if c.code in known:
                continue
            key = _candidate_key(c)
            if key in existing:
                repeated += 1
                continue
            if rights.status == LIVRE:
                old = best.get(key)
                if old is None or (c.downloads, -int(c.code) if c.code.isdigit() else 0) > (
                        old.downloads, -int(old.code) if old.code.isdigit() else 0):
                    best[key] = Choice(c.code, c.language, c.downloads, classifier.themes(c.subjects))
            elif not any(KNOWN_DEATH in r for r in rights.reasons):
                # Quem ainda está protegido por data conhecida só espera; os outros precisam de uma decisão.
                if key not in doubtful or doubtful[key][0] < c.downloads:
                    doubtful[key] = (c.downloads, c.code)
        chosen = [c.code for c in choose(best.values(), goal=settings.weekly_goal, weights=settings.weights, done=done,
                                         theme_counts=counts)]
        # Se quase tudo estiver parando na conferência, não adianta despejar centenas de livros na fila.
        chosen = chosen[:max(0, 2 * settings.weekly_goal - tried)]
        quota = max(0, settings.review_quota - reviews) if chosen or totals else 0
        review = [code for _, code in sorted(doubtful.values(), key=lambda x: (-x[0], x[1]))[:quota]]
        wanted = {code: i for i, code in enumerate(chosen + review)}
        found = {c.code: c for c in self.candidates() if c.code in wanted}
        info = {"livres": dict(free.most_common()), "em_espera": dict(waiting.most_common()),
                "recusas": dict(refused.most_common()), "ja_no_catalogo": repeated, "conferir": review}
        return [found[code] for code in wanted], info

    def add(self, candidate: Candidate, *, review: bool = False) -> CollectItem:
        item = self.session.scalar(select(CollectItem).where(
            CollectItem.source == candidate.source, CollectItem.code == candidate.code))
        if item is None:
            item = CollectItem(source=candidate.source, code=candidate.code, title=candidate.title, language=candidate.language,
                               stage="candidata", attempts=0, reason="", created_at=self._now(),
                               alerts=json.dumps(candidate.doubts, ensure_ascii=False),
                               record=json.dumps({"candidate": candidate.to_dict(), "review": review}, ensure_ascii=False))
            self.session.add(item)
            self.session.commit()
        return item

    # ------------------------------------------------------------------------------------------ etapas

    def _book_folder(self, item: CollectItem) -> Path:
        return self.folder / "livros" / f"{int(item.code)}" if item.code.isdigit() else self.folder / "livros" / f"item-{item.id}"

    def process(self, item: CollectItem) -> str:
        """Leva o livro até o fim ou até o erro. Cada etapa é idempotente: repetir não baixa nem cadastra de novo."""
        steps = {"candidata": (self._fetch, "baixada"), "baixada": (self._clean, "limpa"), "limpa": (self._convert, "convertida"),
                 "convertida": (self._register, "classificada"), "classificada": (self._finish, None)}
        folder = self._book_folder(item)
        started = time.monotonic()
        try:
            while item.stage in steps:
                step, following = steps[item.stage]
                stage = item.stage
                self.session.commit()
                self._retry_locked(lambda: step(item, folder))
                if following and item.stage == stage:
                    item.stage = following
                self.session.commit()
        except StopRun:
            self.session.rollback()
            raise
        except LibraryStorageError as error:
            self.session.rollback()
            raise StopRun(str(error)) from error
        except (CleanError, catalog.DuplicateFile) as error:
            self._close(item, "recusada", str(error))
        except (http.TemporaryError, render_pdf.RenderError, OSError, OperationalError) as error:
            self._postpone(item, error)
        except http.FetchError as error:
            self._close(item, "falhou", str(error))
        except Exception as error:  # noqa: BLE001 — um livro estranho não derruba a execução; o tipo do erro fica no registro
            logger.exception("Falha inesperada no item %s", item.code)
            self._postpone(item, error)
        if item.stage not in OPEN_STAGES:
            shutil.rmtree(folder, ignore_errors=True)
        self.report.stages[item.stage] += 1
        self.report.languages[item.language] += item.stage in ("publicada", "conferencia")
        if item.reason:
            self.report.reasons[item.reason[:160]] += 1
        self.report.seconds += time.monotonic() - started
        return item.stage

    def _retry_locked(self, step: Callable[[], None]) -> None:
        for attempt in range(4):
            try:
                step()
                return
            except OperationalError:
                self.session.rollback()
                if attempt == 3:
                    raise
                self._sleep(2)

    def _close(self, item: CollectItem, stage: str, reason: str) -> None:
        self.session.rollback()
        item.stage, item.reason, item.finished_at = stage, reason, self._now()
        self.session.commit()

    def _postpone(self, item: CollectItem, error: Exception) -> None:
        self.session.rollback()
        known = isinstance(error, (http.FetchError, render_pdf.RenderError))
        item.reason = str(error) if known else f"Erro inesperado ({type(error).__name__})."
        if isinstance(error, render_pdf.LowMemory):
            item.next_attempt_at = self._now() + timedelta(hours=12)  # já vale na noite seguinte
            self.session.commit()
            return
        item.attempts += 1
        if item.attempts >= MAX_ATTEMPTS:
            item.stage, item.finished_at = "falhou", self._now()
        else:
            item.next_attempt_at = self._now() + timedelta(days=2 ** (item.attempts - 1))
        self.session.commit()

    @staticmethod
    def _candidate(item: CollectItem) -> Candidate:
        return Candidate.from_dict(json.loads(item.record)["candidate"])

    def _fetch(self, item: CollectItem, folder: Path) -> None:
        candidate = self._candidate(item)
        if candidate.refusal or not candidate.file_url:
            raise CleanError(candidate.refusal or "A fonte não oferece o livro em HTML.")
        if not resources.room_for_book(self.session, self.library):
            raise StopRun("Não há espaço para mais livros na biblioteca.")
        self.session.commit()
        # O destino só aparece com o arquivo inteiro: se já está lá, a queda foi antes de gravar a etapa.
        if not (folder / "pacote.zip").is_file():
            self._download(candidate.file_url, folder / "pacote.zip")

    def _clean(self, item: CollectItem, folder: Path) -> None:
        if not (folder / "pacote.zip").is_file():
            item.stage = "candidata"
            return
        candidate = self._candidate(item)
        book = clean_package(folder / "pacote.zip", folder, {p.role for p in candidate.people})
        if 0 < len(book.missing) <= MAX_LOOSE_IMAGES and (extras := self._loose_images(candidate, book.missing, folder)):
            book = clean_package(folder / "pacote.zip", folder, {p.role for p in candidate.people}, extras)
        item.alerts = json.dumps(list(dict.fromkeys([*candidate.doubts, *book.alerts])), ensure_ascii=False)

    def _loose_images(self, candidate: Candidate, missing: list[str], folder: Path) -> dict[str, Path]:
        """Alguns pacotes da fonte vêm sem as imagens, que ficam soltas ao lado deles. O que não vier segue no alerta."""
        self.session.commit()
        found = {}
        for number, name in enumerate(dict.fromkeys(n for n in missing if n)):
            target = folder / "avulsas" / str(number)
            if not target.is_file():
                try:
                    self._download(f"{candidate.file_url.rsplit('/', 1)[0]}/{quote(name)}", target, max_bytes=20 * 1024 * 1024)
                except http.TemporaryError:
                    raise
                except http.FetchError:
                    continue
            found[name] = target
        return found

    def _convert(self, item: CollectItem, folder: Path) -> None:
        if not (folder / "limpo.json").is_file():
            item.stage = "baixada"
            return
        candidate, book = self._candidate(item), CleanBook.load(folder)
        needed, largest = render_pdf.memory_needed(book), resources.largest_conversion()
        self.session.commit()
        if largest is not None and needed > largest:
            raise CleanError(f"Livro grande demais para converter neste computador: pediria perto de {needed / 1024:.1f} GB "
                             "de memória.".replace(".", ",", 1))
        if needed > get_settings(self.session).min_free_memory_mb and not self._memory(needed):
            raise render_pdf.LowMemory("Pouca memória livre para um livro deste tamanho.")
        self.session.commit()
        info = self._render(book, self._imprint(candidate), folder)
        found = render_pdf.layout_alerts(folder / "livro.pdf", book)
        if render_pdf.too_short(info, book):
            found.append("O PDF ficou com menos páginas do que o texto pede.")
        if found:
            item.alerts = json.dumps(list(dict.fromkeys([*json.loads(item.alerts), *found])), ensure_ascii=False)

    def _imprint(self, c: Candidate) -> render_pdf.Imprint:
        def year(value):
            return "?" if not value else f"{-value} a.C." if value < 0 else str(value)

        def years(p):
            return f" ({year(p.birth_year)}–{year(p.death_year)})" if p.birth_year or p.death_year else ""

        def names(role):
            return ", ".join(p.name for p in c.people if p.role == role)

        labels = {"tradutor": "Tradução", "organizador": "Organização", "ilustrador": "Ilustrações", "prefaciador": "Prefácio"}
        people = ", ".join(f"{p.name}{years(p)}" for p in c.people)
        rights = (f"Situação de direitos: domínio público no Brasil (Lei 9.610/1998, art. 41). Participaram: {people}."
                  if candidate_rights(c, self._now().astimezone().date()).status == LIVRE
                  else "Situação de direitos: conferida pela administração da biblioteca.")
        return render_pdf.Imprint(
            c.title, c.subtitle, c.language, names("autor") or names("organizador"),
            tuple(f"{label}: {names(role)}" for role, label in labels.items() if names(role)),
            self.connector.name, c.page_url, c.year, rights, self._now().astimezone().date())

    def _register(self, item: CollectItem, folder: Path) -> None:
        if item.work_id is not None:
            return
        pdf = folder / "livro.pdf"
        if not pdf.is_file():
            item.stage = "limpa"
            return
        c = self._candidate(item)
        info = check_pdf(pdf)
        self._keep_html(item, folder)
        self.session.commit()
        pdf, info = self._with_cover(c, pdf, info)
        try:
            work = self._create_work(c)
            with open(pdf, "rb") as handle, receive(self.session, iter(lambda: handle.read(1024 * 1024), b"")) as incoming:
                catalog.attach_pdf(self.session, work, incoming, info, get_store(), is_generated=True)
                item.work_id, item.stage = work.id, "classificada"
                self.session.commit()
        except BaseException:
            self.session.rollback()
            raise

    def _create_work(self, c: Candidate) -> Work:
        work = catalog.create_work(self.session, catalog.WorkInput(
            title=c.title, subtitle=c.subtitle, original_title=c.original_title, language=c.language, year=c.year,
            people=c.people, source_name=self.connector.name, source_url=c.page_url))
        work.source, work.source_id, work.status = c.source, c.code, "conferencia"
        catalog.add_subjects(self.session, work, c.subjects)
        subjects.classify_work(self.session, work, subjects.Classifier(self.session))
        return work

    def _with_cover(self, c: Candidate, pdf: Path, info: PdfInfo) -> tuple[Path, PdfInfo]:
        """PDF com a mesma capa do site. Se ela falhar, o livro segue com a capa em texto."""
        target = pdf.with_name("livro-com-capa.pdf")
        try:
            try:  # a ficha passa pelo catálogo e é desfeita: o banco não fica preso enquanto a capa é desenhada
                work = self._create_work(c)
                self.session.flush()
                self.session.refresh(work)
                data = replace(cover_data(work), pages=info.pages)
            finally:
                self.session.rollback()
            return target, render_pdf.add_cover(pdf, data, target)
        except OperationalError:  # banco ocupado: tenta o livro de novo mais tarde
            raise
        except Exception:
            logger.exception("Falha ao pôr a capa no PDF de %s-%s", c.source, c.code)
            return pdf, info

    def _keep_html(self, item: CollectItem, folder: Path) -> None:
        """O HTML limpo fica guardado para a voz e a leitura adaptada (US3.4)."""
        target = self.library / "html" / f"{item.source}-{item.code}.zip"
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_suffix(".parte")
        with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.write(folder / "limpo.json", "limpo.json")
            for image in sorted((folder / "imagens").glob("*")):
                archive.write(image, f"imagens/{image.name}", zipfile.ZIP_STORED)
        os.replace(partial, target)

    def _finish(self, item: CollectItem, _folder: Path) -> None:
        self._prepare_text(item)
        settle(self.session, item, get_settings(self.session), self._now())

    def _prepare_text(self, item: CollectItem) -> None:
        """Deixa o modo leitura pronto, para o primeiro leitor não esperar. Se falhar, ele é preparado na primeira abertura."""
        work = self.session.get(Work, item.work_id) if item.work_id else None
        if work is None:
            return
        try:
            prepared_file(work)
        except ReadingError:
            logger.exception("Falha ao preparar o texto de %s-%s", item.source, item.code)

    # ------------------------------------------------------------------------------------------ execuções

    @contextmanager
    def recorded(self, kind: str) -> Iterator[CollectRun]:
        self.session.execute(delete(CollectRun).where(CollectRun.started_at < self._now() - KEEP_RUNS))
        run = CollectRun(kind=kind, started_at=self._now(), outcome="Em andamento.")
        self.session.add(run)
        self.session.commit()
        try:
            yield run
        except StopRun as stop:
            run.outcome = str(stop)
        except http.FetchError as error:
            run.outcome = f"Não foi possível ler o catálogo da fonte: {error}"
        except BaseException as error:
            self.session.rollback()
            run.outcome = f"Interrompido ({type(error).__name__})."
            raise
        finally:
            run.finished_at, run.report = self._now(), self.report.to_json()
            self.session.commit()

    def _checkpoint(self, scheduled: bool) -> CollectorSettings:
        """Antes de cada livro: a pausa e o horário valem na hora; memória curta espera em vez de insistir."""
        settings = get_settings(self.session)
        self.session.commit()
        waited = 0
        while True:
            if scheduled:
                settings = get_settings(self.session)
                self.session.commit()
                if not settings.weekly_enabled:
                    raise StopRun("A coleta semanal está desligada.")
                if not settings.start_hour <= self._now().astimezone().hour < settings.end_hour:
                    raise StopRun("Fim do horário da coleta.")
            if self._memory(settings.min_free_memory_mb):
                return settings
            if waited >= (4 * 3600 if scheduled else 600):
                raise StopRun("Pouca memória livre no computador.")
            self._sleep(60)
            waited += 60

    def _set_pause(self, settings: CollectorSettings) -> None:
        if self._fetcher is None:
            from dataclasses import replace

            pause = max(self.connector.limits.pause_seconds, settings.pause_seconds)
            self._fetcher = http.Fetcher(replace(self.connector.limits, pause_seconds=pause))

    def run_week(self, *, scheduled: bool) -> None:
        with self.recorded("coleta"):
            settings = self._checkpoint(scheduled)
            self._set_pause(settings)
            self.refresh_catalog()
            reevaluate(self.session, self._now())
            for item in self._resumable():
                self._checkpoint(scheduled)
                self.process(item)
            while True:
                settings = self._checkpoint(scheduled)
                planned, info = self.plan(settings)
                self.report.extra = {"livres_na_fonte": sum(info["livres"].values()), "em_espera": sum(info["em_espera"].values())}
                if not planned:
                    break
                review = set(info["conferir"])
                for candidate in planned:
                    self._checkpoint(scheduled)
                    self.process(self.add(candidate, review=candidate.code in review))
            raise StopRun("Meta da semana atingida ou sem mais candidatos.")

    def run_codes(self, codes: list[str]) -> None:
        """Livros pedidos pelo número (piloto). Passam pelas mesmas regras de todos os outros."""
        with self.recorded("pedido"):
            settings = self._checkpoint(False)
            self._set_pause(settings)
            self.refresh_catalog()
            found = {c.code: c for c in self.candidates() if c.code in set(codes)}
            missing = [c for c in codes if c not in found]
            for code in codes:
                if code in found:
                    self._checkpoint(False)
                    item = self.add(found[code])
                    item.next_attempt_at = None
                    if item.stage in OPEN_STAGES:
                        self.process(item)
            raise StopRun("Concluído." + (f" Fora do catálogo da fonte: {', '.join(missing)}." if missing else ""))

    def _resumable(self) -> list[CollectItem]:
        now = self._now()
        items = self.session.scalars(select(CollectItem).where(
            CollectItem.source == self.connector.source, CollectItem.stage.in_(OPEN_STAGES)).order_by(CollectItem.id))
        return [i for i in items if i.next_attempt_at is None or i.next_attempt_at <= now]

    def simulate(self) -> dict:
        """Mostra o que entraria na semana. Não baixa livro nem publica; só o catálogo pode ser atualizado."""
        with self.recorded("simulacao") as run:
            self._set_pause(get_settings(self.session))
            self.refresh_catalog()
            planned, info = self.plan(get_settings(self.session), totals=True)
            review = set(info.pop("conferir"))
            classifier = subjects.Classifier(self.session)
            languages, themes, categories, rows = Counter(), Counter(), Counter(), []
            for c in planned:
                keys = subjects.translate(c.subjects, classifier.mapping)[0]
                if c.code not in review:
                    languages[c.language] += 1
                    themes.update(k[5:] for k in keys if k.startswith("tema:"))
                    categories.update(k[10:] for k in keys if k.startswith("categoria:"))
                rows.append({"codigo": c.code, "titulo": c.title, "autor": ", ".join(p.name for p in c.people if p.role == "autor"),
                             "lingua": c.language, "conferir": c.code in review})
            self.report.extra = {**info, "escolhidos_por_lingua": languages, "temas": dict(themes.most_common(40)),
                                 "categorias": dict(categories.most_common(40)), "escolhidos": rows}
            run.outcome = "Simulação concluída: nada foi baixado nem publicado."
        return self.report.extra


# ------------------------------------------------------------------------------------------------ publicação

def pending_reasons(session: Session, item: CollectItem, work: Work, settings: CollectorSettings) -> list[str]:
    """Tudo o que impede a publicação automática (plano, decisão 7)."""
    rights = catalog.current_rights(work)
    reasons = [*json.loads(item.alerts), *rights.reasons, *catalog.pending(work), *(f.warnings for f in work.files if f.warnings)]
    twins = [w.id for w in session.scalars(select(Work).where(Work.slug == work.slug, Work.language == work.language, Work.id != work.id))
             if _work_key(w) == _work_key(work)]
    if twins:
        reasons.append(f"Pode ser repetido: já existe o livro nº {twins[0]} com o mesmo título, autor e língua.")
    if not reasons and not settings.auto_publish:
        reasons.append(WAITS_FOR_YOU)
    return list(dict.fromkeys(reasons))


def settle(session: Session, item: CollectItem, settings: CollectorSettings, now: datetime) -> str:
    """Publica se nada impede; senão deixa em conferência com os motivos. Nunca mexe no que o administrador decidiu."""
    work = catalog.get_work(session, item.work_id) if item.work_id else None
    if work is None or work.status in ("publicada", "retirada"):
        if work is not None:
            item.stage = "publicada" if work.status == "publicada" else "recusada"
        else:
            item.stage, item.reason = "recusada", "A ficha do livro foi apagada."
    elif reasons := pending_reasons(session, item, work, settings):
        work.status, work.status_reason = "conferencia", " ".join(reasons)
        item.stage, item.reason = "conferencia", " ".join(reasons)
        index_work(session, work.id)
    else:
        catalog.publish(session, work)
        item.stage, item.reason = "publicada", ""
    item.finished_at = item.finished_at or now
    session.flush()
    return item.stage


def reevaluate(session: Session, now: datetime, work_ids: list[int] | None = None) -> int:
    """Olha de novo quem espera: virada de ano, assunto mapeado, ficha corrigida ou publicação automática ligada."""
    settings, published = get_settings(session), 0
    query = select(CollectItem).where(CollectItem.stage == "conferencia")
    if work_ids is not None:
        query = query.where(CollectItem.work_id.in_(work_ids))
    for item in list(session.scalars(query)):
        published += settle(session, item, settings, now) == "publicada"
    session.commit()
    return published
