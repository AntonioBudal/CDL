"""EXP-047 — coleta os documentos manuscritos do Arquivo LdoD: transcrição autoral com riscados,
acréscimos e substituições marcados, e os fac-símiles, só dos documentos com uma imagem por página
transcrita. Retomável (``estado.json``). Downloads pelo PowerShell, como no EXP-046 (o servidor não
envia o certificado intermediário; a verificação nunca é desligada). Ambiente do subprojeto.

Uso: ``python collect.py [--limit N]``
Saída: ``D:/Leitorum-DI/trabalho/exp-047/ldod/{html,paginas,fonte}/``, ``manifesto.jsonl``,
``coleta.json``.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve()
_EXP046 = _HERE.parents[2] / "EXP-046-busca-portugues-moderno/harness"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ldod = _load("exp047_ldod", _HERE.parent / "ldod.py")
sources = _load("exp046_sources", _EXP046 / "sources.py")
sample = _load("exp046_sample", _EXP046 / "sample.py")

BASE = "https://ldod.uc.pt"
OUT = Path("D:/Leitorum-DI/trabalho/exp-047/ldod")
LICENSE = "CC BY-NC 4.0 (itens do Arquivo LdoD; edições críticas fora)"
PAUSE = 0.5


def get(url: str, target: Path, manifest, kind: str) -> bytes:
    data = sample.fetch_powershell(url, target)
    sample.record(manifest, url, target, data, LICENSE, kind)
    time.sleep(PAUSE)
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    for sub in ("html", "paginas", "fonte"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    state_path = OUT / "estado.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.is_file() else {}
    with open(OUT / "manifesto.jsonl", "a", encoding="utf-8") as manifest:
        listing = get(f"{BASE}/source/list", OUT / "lista.html", manifest, "lista")
        docs = ldod.documents(listing.decode("utf-8", "replace"))
        if args.limit:
            docs = docs[: args.limit]
        started = time.monotonic()
        for n, doc in enumerate(docs, 1):
            name = doc["wit"].rsplit("/", 1)[-1]
            if name in state:
                continue
            witness = get(
                BASE + doc["wit"], OUT / "html" / f"{name}.testemunha.html", manifest, "testemunha"
            )
            interp = ldod.interp_id(witness.decode("utf-8", "replace"))
            if interp is None:
                state[name] = {"motivo": "sem_identificador"}
                continue
            url = (
                f"{BASE}/fragments/fragment/inter/authorial?interp%5B%5D={interp}"
                "&diff=false&del=true&ins=true&subst=true&notes=false&facs=false"
            )
            authorial = get(url, OUT / "html" / f"{name}.html", manifest, "transcricao")
            pages = sources.ldod_pages(authorial.decode("utf-8", "replace"))
            if not ldod.eligible(len(pages), len(doc["facs"])):
                state[name] = {
                    "motivo": "contagem_diferente",
                    "texto": len(pages),
                    "imagens": len(doc["facs"]),
                }
                continue
            written = []
            try:
                for k, (facs, lines) in enumerate(zip(doc["facs"], pages, strict=True), 1):
                    page = f"{name}_{k}"
                    written += [OUT / "paginas" / f"{page}.jpg", OUT / "fonte" / f"{page}.json"]
                    get(BASE + facs, written[-2], manifest, "imagem")
                    written[-1].write_text(
                        json.dumps(
                            {"page": page, "lines": [list(x) for x in lines]}, ensure_ascii=False
                        ),
                        "utf-8",
                    )
            except subprocess.CalledProcessError:  # fac-símile listado mas ausente (404)
                for path in written:
                    path.unlink(missing_ok=True)
                state[name] = {"motivo": "imagem_ausente"}
            else:
                state[name] = {"motivo": "ok", "paginas": len(pages)}
            state_path.write_text(json.dumps(state, ensure_ascii=False), "utf-8")
            if n % 10 == 0:
                minutes = (time.monotonic() - started) / 60
                print(f"{n}/{len(docs)} documentos ({minutes:.1f} min)", flush=True)
        state_path.write_text(json.dumps(state, ensure_ascii=False), "utf-8")
    reasons = Counter(v["motivo"] for v in state.values())
    summary = {
        "documentos": len(docs),
        "motivos": dict(reasons),
        "paginas": sum(v.get("paginas", 0) for v in state.values()),
    }
    (OUT / "coleta.json").write_text(json.dumps(summary, indent=1), "utf-8")
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
