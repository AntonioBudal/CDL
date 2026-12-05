"""EXP-055 — o leitor sem treino (C0) lê as linhas limpas do Emuru. ``--pilot``: as 40 do piloto,
com os portões P1–P3 e a escolha de N (``piloto.json``); sem a opção: as N linhas, com o CER de cada
uma para o filtro de falha do gerador (``filtro.json``). Linha vazia conta como CER 1. Só números.
Ambiente do EXP-014 (``envs/ft``).

Uso: ``python c0_read.py --pilot`` ou ``python c0_read.py``
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-055")
HARNESS = Path(__file__).resolve().parent
EXPERIMENTS = HARNESS.parents[1]


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    r051 = _module(EXPERIMENTS / "EXP-051-erro-por-tipo-de-palavra/harness/read.py", "exp051_read")
    dec = _module(HARNESS / "decide.py", "exp055_decide")
    ev = r051.ev
    log = json.loads((WORK / "geracao.json").read_text("utf-8"))
    frases = [f for f in json.loads((WORK / "frases.json").read_text("utf-8")) if f["id"] in log]
    frases = [f for f in frases if f["pilot"] == args.pilot]
    items = [
        {"id": f["id"], "image": str(WORK / "emuru-limpo" / f"{f['id']}.png"), "text": f["text"]}
        for f in frases
        if not log[f["id"]]["vazia"]
    ]
    ev.torch.set_num_threads(4)
    ev.wait_ram(1.5e9)
    model, characters = ev.load()
    ev.freeze_batchnorm(model)
    rows = {r["id"]: r for r in r051.read(model, characters, items)}
    per_line, chars, edits = {}, 0, 0
    for f in frases:
        ref = ev.norm(f["text"])
        distance = ev.align(ref, rows[f["id"]]["hyp"])[0] if f["id"] in rows else len(ref)
        per_line[f["id"]] = round(distance / max(1, len(ref)), 4)
        chars += len(ref)
        edits += distance
    cer = round(edits / max(1, chars), 4)
    fail = round(sum(v > 0.80 for v in per_line.values()) / max(1, len(per_line)), 4)
    if args.pilot:
        summary = json.loads((WORK / "geracao-resumo.json").read_text("utf-8"))["piloto"]
        result = {
            "linhas": len(frases),
            "cer_c0": cer,
            "taxa_de_falha": fail,
            "mediana_s": summary["mediana_s"],
            "pico_gb": summary["pico_gb"],
            "portoes": dec.gates(summary["pico_gb"], summary["mediana_s"], cer, fail),
            "cer_por_linha": per_line,
        }
        (WORK / "piloto.json").write_text(json.dumps(result, indent=1), "utf-8")
    else:
        (WORK / "filtro.json").write_text(json.dumps(per_line), "utf-8")
        result = {"linhas": len(frases), "cer_c0": cer, "taxa_de_falha": fail}
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
