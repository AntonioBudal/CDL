"""EXP-063 — rascunhos dos pré-rotuladores e medidas por conjunto:

* P0: leitor do site, guloso;
* P1: leitor do site + modelo de língua do motor (PTPD + ENPD, escolha por linha, α 0,5, β 3);
* P2: E1 s4321 (EXP-061, só ``APPROVED``) + o mesmo modelo de língua, α 0,3, β 2 (E1d).

Para cada linha: leitura, confiança gulosa do leitor (a da fila), distância e erro de acentos. Grava
os rascunhos só no D: (``rascunhos-<P>.json``) e as medidas, só números, em ``medidas.json``.
Ambiente do subprojeto.

Uso: ``uv run python rascunhos.py``
"""

from __future__ import annotations

import ctypes
import importlib.util
import json
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
WORK = Path("D:/Leitorum-DI/trabalho/exp-063")
OLD = {
    "site": Path("D:/Leitorum-DI/trabalho/exp-059/probs"),
    "e1": Path("D:/Leitorum-DI/trabalho/exp-061/probs-s4321"),
}
SETS = ("ldod", "traprinq", "validacao", "validacao_gnhk")
PRELABELERS = {
    "P0": ("site", None),
    "P1": ("site", (0.5, 3.0)),
    "P2": ("e1", (0.3, 2.0)),
}


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


tempo = _load(HERE / "tempo.py", "e063_tempo")
limite = _load(EXPERIMENTS / "EXP-062-descoberta-de-manuscrito-moderno/harness/limite.py", "e062_l")


def rows_of(reader: str, name: str) -> list[dict]:
    folder = WORK / f"probs-{reader}" if name in ("ldod", "traprinq") else OLD[reader]
    return json.loads((folder / f"{name}.json").read_text("utf-8"))


def free_gb() -> float:
    class Status(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
            (name, ctypes.c_ulonglong)
            for name in ("total", "avail", "pagetotal", "pageavail", "vtotal", "vavail", "ext")
        ]

    status = Status()
    status.length = ctypes.sizeof(Status)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    return status.avail / 1e9


def wait_ram(minimum: float = 1.5) -> None:
    """Espera RAM livre (a máquina é compartilhada; regra do subprojeto: ≥ 1,5 GB)."""
    while free_gb() < minimum:
        print(f"esperando RAM: {free_gb():.2f} GB livres", flush=True)
        time.sleep(60)


def measure(lines: list[dict], r057) -> dict:
    """``r057``: o run.py do EXP-057 (``accent_errors`` e ``ACCENTED`` em Python puro)."""
    chars = sum(len(x["ref"]) for x in lines)
    edits = sum(tempo.distance(x["ref"], x["hyp"]) for x in lines)
    accented = sum(sum(c in r057.ACCENTED for c in x["ref"]) for x in lines)
    wrong = sum(r057.accent_errors(x["ref"], x["hyp"]) for x in lines)
    seconds = [tempo.line_seconds(x["ref"], x["hyp"]) for x in lines]
    half = tempo.queue_half(lines)
    return {
        "linhas": len(lines),
        "cer": round(edits / max(1, chars), 4),
        "acentos": round(wrong / max(1, accented), 4),
        "certas": round(sum(x["ref"] == x["hyp"] for x in lines) / max(1, len(lines)), 4),
        "segundos_por_linha": round(statistics.fmean(seconds), 2) if seconds else 0.0,
        "por_hora": round(tempo.pace(lines), 1),
        "por_hora_metade": round(tempo.pace(half), 1),
        "cer_metade": round(
            sum(tempo.distance(x["ref"], x["hyp"]) for x in half)
            / max(1, sum(len(x["ref"]) for x in half)),
            4,
        ),
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    r059 = _load(EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/run.py", "r059")
    r057 = r059.r057
    wait_ram()
    characters = r059._characters()
    lms = {"PT": r059.load_lm("PTPD"), "EN": r059.load_lm("ENPD")}
    results = {}
    for pre, (reader, params) in PRELABELERS.items():
        drafts = {}
        for name in SETS:
            wait_ram()
            rows = [r for r in rows_of(reader, name) if r["ref"]]
            if params:
                reads, _ = r059.decode_rows(rows, characters, lms, *params)
            else:
                reads, _ = r059.decode_rows(rows, characters, {}, None, None)
            lines = [
                {
                    "id": row["id"],
                    "ref": r057.norm(read["ref"]),
                    "hyp": read["hyp"],
                    "conf": round(limite.greedy_confidence(row["frames"]), 4),
                }
                for row, read in zip(rows, reads, strict=True)
            ]
            drafts[name] = lines
            results.setdefault(pre, {})[name] = measure(lines, r057)
            print(pre, name, json.dumps(results[pre][name]), flush=True)
        (WORK / f"rascunhos-{pre}.json").write_text(json.dumps(drafts, ensure_ascii=False), "utf-8")
    (WORK / "medidas.json").write_text(json.dumps(results, indent=1), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
