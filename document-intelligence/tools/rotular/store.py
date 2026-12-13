"""Gravação do rotulador: aprovação vira item de linha no catálogo (fonte ``rotulador-<origem>``,
mesma licença e situação da origem, item de origem e pré-rotulador em ``extra``); descarte e tempos
ficam num registro JSONL ao lado da fila (só ids e números, nunca texto)."""

from __future__ import annotations

import json
import time
from pathlib import Path

from tools.catalogo import Catalog


class Session:
    def __init__(self, catalog, queue: list[dict], log_path: Path):
        """``catalog``: um ``Catalog`` ou uma função que o abre. Com a função, o catálogo é aberto
        no primeiro uso, na linha de execução de quem usa (o SQLite não troca de linha)."""
        self._catalog = catalog if isinstance(catalog, Catalog) else None
        self._factory = None if isinstance(catalog, Catalog) else catalog
        self.queue = queue
        self.log_path = log_path
        self.done = self._done()

    @property
    def catalog(self) -> Catalog:
        if self._catalog is None:
            self._catalog = self._factory()
        return self._catalog

    def close(self) -> None:
        if self._catalog is not None:
            self._catalog.close()
            self._catalog = None

    def _done(self) -> set[str]:
        if not self.log_path.is_file():
            return set()
        lines = self.log_path.read_text("utf-8").splitlines()
        return {json.loads(line)["item"] for line in lines if line.strip()}

    def pending(self) -> list[dict]:
        return [e for e in self.queue if e["item"] not in self.done]

    def _entry(self, item_id: str) -> dict:
        for entry in self.queue:
            if entry["item"] == item_id:
                return entry
        raise KeyError(item_id)

    def _log(self, record: dict) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")
        self.done.add(record["item"])

    def _target(self, origin: dict) -> str:
        target = f"rotulador-{origin['source_id']}"
        if not self.catalog.source(target, required=False):
            self.catalog.add_source(
                target,
                name=f"Rotulador local — {origin['name']}",
                url=origin["url"],
                license=origin["license"],
                conditions=[c for c in (origin["conditions"] or "").split(",") if c],
                status=origin["status"],
                access="rotulador local (EXP-063)",
                notes=f"linhas revisadas no rotulador a partir de {origin['source_id']}",
            )
        return target

    def image(self, item_id: str) -> bytes:
        item = self.catalog.item(item_id)
        return self.catalog.file_path(item["sha256"]).read_bytes()

    def approve(self, item_id: str, text: str, seconds: float) -> str:
        entry = self._entry(item_id)
        text = " ".join(text.split())
        if not text:
            raise ValueError("texto vazio: use descartar")
        item = self.catalog.item(item_id)
        origin = self.catalog.source(item["source_id"])
        result = self.catalog.ingest_line(
            self._target(origin),
            item["native_id"],
            image=self.image(item_id),
            text=text,
            license=item["license"],
            status=item["status"],
            language=item["language"],
            acquired_via="rotulador",
            extra={"origem": item_id, "pre_rotulador": entry["pre_rotulador"]},
        )
        self.catalog.flush()
        self._log(
            {
                "item": item_id,
                "acao": "aprovado",
                "editado": text != entry["rascunho"],
                "segundos": round(seconds, 2),
                "quando": time.time(),
            }
        )
        return result.item_id

    def discard(self, item_id: str, seconds: float) -> None:
        self._entry(item_id)
        self._log(
            {
                "item": item_id,
                "acao": "descartado",
                "segundos": round(seconds, 2),
                "quando": time.time(),
            }
        )

    def summary(self) -> dict:
        records = []
        if self.log_path.is_file():
            records = [json.loads(x) for x in self.log_path.read_text("utf-8").splitlines() if x]
        seconds = sum(r["segundos"] for r in records)
        approved = [r for r in records if r["acao"] == "aprovado"]
        return {
            "feitas": len(records),
            "aprovadas": len(approved),
            "editadas": sum(r["editado"] for r in approved),
            "descartadas": len(records) - len(approved),
            "segundos": round(seconds, 1),
            "por_hora": round(3600 * len(approved) / seconds, 1) if seconds else 0.0,
            "faltam": len(self.pending()),
        }
