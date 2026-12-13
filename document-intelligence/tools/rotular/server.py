"""Servidor local do rotulador (protótipo do EXP-063): só ``127.0.0.1``, biblioteca padrão.

Uso, a partir de ``document-intelligence/``::

    uv run python -m tools.rotular.server --fila D:/Leitorum-DI/trabalho/exp-063/fila-ldod.json

e abrir http://127.0.0.1:8767/. O registro de tempos fica ao lado da fila (``*.registro.jsonl``).

Teclas: ``Enter`` aprova o texto do campo (corrigido ou não); ``Delete`` com o cursor no fim do
texto descarta a linha (no fim, ``Delete`` não apagaria nada).
"""

from __future__ import annotations

import argparse
import json
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from tools.catalogo import Catalog

from . import fila
from .store import Session

STATIC = Path(__file__).resolve().parent / "static"
LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}
MAX_BODY = 64 * 1024
FILES = {"/": ("index.html", "text/html; charset=utf-8"), "/app.js": ("app.js", "text/javascript")}


class Handler(BaseHTTPRequestHandler):
    server_version = "LeitorumRotular/1"
    session: Session  # definido em make_server

    def log_message(self, format: str, *args) -> None:  # noqa: A002 — assinatura da base
        sys.stderr.write(
            f"{self.command} {urlparse(self.path).path} {args[1] if len(args) > 1 else ''}\n"
        )

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self'; style-src 'self' 'unsafe-inline'; "
            "script-src 'self'; connect-src 'self'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode(), "application/json")

    def _guard(self) -> bool:
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        if host not in LOCAL_HOSTS:
            self._json(HTTPStatus.FORBIDDEN, {"error": "host não permitido"})
            return False
        return True

    def _next(self) -> dict:
        pending = self.session.pending()
        payload = {"resumo": self.session.summary()}
        if pending:
            entry = pending[0]
            payload["linha"] = {
                "item": entry["item"],
                "rascunho": entry["rascunho"],
                "indice": self.session.queue.index(entry),
                "total": len(self.session.queue),
            }
        return payload

    def do_GET(self) -> None:  # noqa: N802 — nome da base
        if not self._guard():
            return
        url = urlparse(self.path)
        if url.path in FILES:
            name, kind = FILES[url.path]
            self._send(HTTPStatus.OK, (STATIC / name).read_bytes(), kind)
        elif url.path == "/api/proxima":
            self._json(HTTPStatus.OK, self._next())
        elif url.path == "/img":
            try:
                index = int(parse_qs(url.query)["i"][0])
                entry = self.session.queue[index]
            except (KeyError, ValueError, IndexError):
                self._json(HTTPStatus.NOT_FOUND, {"error": "linha inexistente"})
                return
            self._send(HTTPStatus.OK, self.session.image(entry["item"]), "image/png")
        else:
            self._json(HTTPStatus.NOT_FOUND, {"error": "não encontrado"})

    def do_POST(self) -> None:  # noqa: N802
        if not self._guard():
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            self._json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "corpo grande demais"})
            return
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
            item, seconds = body["item"], float(body["segundos"])
            path = urlparse(self.path).path
            if path == "/api/aprovar":
                self.session.approve(item, str(body["texto"]), seconds)
            elif path == "/api/descartar":
                self.session.discard(item, seconds)
            else:
                self._json(HTTPStatus.NOT_FOUND, {"error": "não encontrado"})
                return
        except (KeyError, ValueError, TypeError, json.JSONDecodeError) as error:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return
        self._json(HTTPStatus.OK, self._next())


def make_server(session: Session, port: int = 8767) -> HTTPServer:
    """Um pedido por vez (uma pessoa rotulando); o catálogo fica na thread do servidor."""
    handler = type("BoundHandler", (Handler,), {"session": session})
    return HTTPServer(("127.0.0.1", port), handler)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tools.rotular.server")
    parser.add_argument("--fila", required=True, type=Path)
    parser.add_argument("--port", type=int, default=8767)
    args = parser.parse_args(argv)
    session = Session(Catalog, fila.load(args.fila), args.fila.with_suffix(".registro.jsonl"))
    httpd = make_server(session, args.port)
    print(f"rotulador em http://127.0.0.1:{args.port}/ ({len(session.pending())} linhas na fila)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        session.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
