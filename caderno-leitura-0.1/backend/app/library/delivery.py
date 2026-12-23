"""Entrega dos arquivos com limites que protegem a internet de casa (FR-010 e FR-011).

O endereço IP fica só na memória deste processo e some em uma hora; nada dele vai para banco ou log.
"""
from __future__ import annotations

import time
from collections import OrderedDict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from threading import Lock
from urllib.parse import quote

from starlette.responses import FileResponse
from starlette.types import Receive, Scope, Send

from app.library.config import get_library_daily_bytes, get_library_hourly_books

HOUR = 3600
MAX_VISITORS = 20_000


class DeliveryLimiter:
    def __init__(self) -> None:
        self._lock = Lock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self._visitors: OrderedDict[str, dict[int, float]] = OrderedDict()
            self._day, self._bytes = "", 0

    def _today(self) -> str:
        return datetime.now(UTC).date().isoformat()

    def retry_after(self, visitor: str, work_id: int) -> int | None:
        """Segundos até poder pedir de novo, ou ``None`` se liberado. Livro já aberto pelo visitante não é cortado."""
        now = time.time()
        with self._lock:
            if self._day != self._today():
                self._day, self._bytes = self._today(), 0
            for key in list(self._visitors):  # em ordem de uso: para no primeiro ainda ativo
                if max(self._visitors[key].values(), default=0) > now - HOUR:
                    break
                del self._visitors[key]
            books = {k: v for k, v in self._visitors.get(visitor, {}).items() if v > now - HOUR}
            if work_id not in books:
                if self._bytes >= get_library_daily_bytes():
                    tomorrow = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
                    return max(1, int(tomorrow.timestamp() - now))
                if len(books) >= get_library_hourly_books():
                    return max(1, int(min(books.values()) + HOUR - now))
            books[work_id] = now
            self._visitors[visitor] = books
            self._visitors.move_to_end(visitor)
            while len(self._visitors) > MAX_VISITORS:
                self._visitors.popitem(last=False)
            return None

    def add_bytes(self, count: int) -> None:
        with self._lock:
            self._bytes += count


limiter = DeliveryLimiter()


class CountedFileResponse(FileResponse):
    """``FileResponse`` (com suporte a intervalos) que soma o que saiu de fato."""

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        async def counted(message) -> None:
            if message["type"] == "http.response.body":
                limiter.add_bytes(len(message.get("body", b"")))
            await send(message)

        # Sem o atalho de envio direto, para que os bytes passem pela contagem.
        extensions = {k: v for k, v in (scope.get("extensions") or {}).items() if k != "http.response.pathsend"}
        await super().__call__({**scope, "extensions": extensions}, receive, counted)


def pdf_response(path: Path, filename: str, sha256: str, *, download: bool) -> CountedFileResponse:
    kind = "attachment" if download else "inline"
    return CountedFileResponse(path, media_type="application/pdf", headers={
        # private: a Cloudflare não guarda cópia de arquivo grande nem de livro retirado.
        "Cache-Control": "private, max-age=3600",
        "Content-Disposition": f"{kind}; filename=\"{filename}\"; filename*=UTF-8''{quote(filename)}",
        "ETag": f'"{sha256}"',
        "X-Robots-Tag": "noindex",
    })
