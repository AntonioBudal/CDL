"""Rede do coletor (FR-004 e US6): um pedido por vez, com pausa, só HTTPS e só os domínios da fonte."""
from __future__ import annotations

import os
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import httpx

from app.library.collector.connector import Limits

USER_AGENT = "LeitorumBot/0.14 (+https://leitorum.com/biblioteca/sobre)"
MAX_REDIRECTS = 5
CHUNK = 256 * 1024


class FetchError(RuntimeError):
    """Não adianta insistir: endereço recusado, arquivo inexistente ou grande demais."""


class TemporaryError(FetchError):
    """Queda de rede ou erro do servidor: tentar outro dia."""


class SourceBlocked(FetchError):
    """403: a fonte não quer o robô. Só o administrador religa."""


class SourceBusy(FetchError):
    """429: esperar até ``retry_at``."""

    def __init__(self, retry_at: datetime) -> None:
        super().__init__(f"A fonte pediu para esperar até {retry_at:%Y-%m-%d %H:%M} UTC.")
        self.retry_at = retry_at


@dataclass(frozen=True)
class Download:
    changed: bool
    size: int = 0
    etag: str = ""
    modified: str = ""


def retry_time(value: str, now: datetime) -> datetime:
    """Respeita ``Retry-After`` em segundos ou data; sem prazo claro, espera um dia."""
    tomorrow = now + timedelta(days=1)
    try:
        moment = now + timedelta(seconds=int(value))
    except (ValueError, OverflowError):
        try:
            moment = parsedate_to_datetime(value)
            moment = moment if moment.tzinfo else moment.replace(tzinfo=UTC)
        except (TypeError, ValueError):
            return tomorrow
    return min(max(moment, now + timedelta(minutes=1)), now + timedelta(days=30))


class Fetcher:
    def __init__(
        self, limits: Limits, *, transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.limits, self._sleep, self._clock = limits, sleep, clock
        self._last: float | None = None
        # trust_env desligado: nada do ambiente (proxy, .netrc) muda o destino nem acrescenta credencial.
        self._client = httpx.Client(
            transport=transport, follow_redirects=False, trust_env=False,
            timeout=httpx.Timeout(30.0, connect=15.0), headers={"User-Agent": USER_AGENT})

    def __enter__(self) -> Fetcher:
        return self

    def __exit__(self, *_exc) -> None:
        self._client.close()

    def _check(self, url: str) -> None:
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.hostname not in self.limits.hosts or parts.port not in (None, 443) \
                or parts.username or parts.password:
            raise FetchError("Endereço fora da lista de domínios da fonte.")

    def _wait(self) -> None:
        if self._last is not None:
            missing = self.limits.pause_seconds - (self._clock() - self._last)
            if missing > 0:
                self._sleep(missing)

    def download(self, url: str, target: Path, *, max_bytes: int | None = None, max_seconds: float = 600,
                 etag: str = "", modified: str = "") -> Download:
        """Baixa para ``target`` por um arquivo temporário; só troca o destino quando chega inteiro."""
        limit = max_bytes or self.limits.max_bytes
        headers = ({"If-None-Match": etag} if etag else {}) | ({"If-Modified-Since": modified} if modified else {})
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(target.name + ".parte")
        try:
            for _ in range(MAX_REDIRECTS + 1):
                self._check(url)
                self._wait()
                try:
                    with self._client.stream("GET", url, headers=headers) as response:
                        if response.has_redirect_location:  # is_redirect inclui o 304
                            url = urljoin(url, response.headers.get("location", ""))
                            continue
                        return self._receive(response, target, partial, limit, self._clock() + max_seconds)
                except httpx.HTTPError as error:
                    raise TemporaryError(f"Falha de rede ({type(error).__name__}).") from error
                finally:
                    self._last = self._clock()
            raise FetchError("Redirecionamentos demais.")
        finally:
            partial.unlink(missing_ok=True)

    def _receive(self, response: httpx.Response, target: Path, partial: Path, limit: int, deadline: float) -> Download:
        code = response.status_code
        if code == 304:
            return Download(False)
        if code == 403:
            raise SourceBlocked("A fonte recusou o acesso do robô (403).")
        if code == 429:
            raise SourceBusy(retry_time(response.headers.get("retry-after", ""), datetime.now(UTC)))
        if code >= 500 or code == 408:
            raise TemporaryError(f"A fonte respondeu com erro {code}.")
        if code != 200:
            raise FetchError(f"A fonte respondeu {code}.")
        expected = response.headers.get("content-length", "")
        encoded = response.headers.get("content-encoding", "identity") != "identity"
        if expected.isdigit() and int(expected) > limit:
            raise FetchError("O arquivo passa do tamanho máximo.")
        size = 0
        with open(partial, "wb") as handle:
            for chunk in response.iter_bytes(CHUNK):
                size += len(chunk)
                if size > limit:
                    raise FetchError("O arquivo passa do tamanho máximo.")
                if self._clock() > deadline:
                    raise TemporaryError("O download demorou demais.")
                handle.write(chunk)
        if expected.isdigit() and not encoded and size != int(expected):
            raise TemporaryError("O download veio incompleto.")
        os.replace(partial, target)
        return Download(True, size, response.headers.get("etag", ""), response.headers.get("last-modified", ""))
