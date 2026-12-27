"""EXP-066 — o quadro do erro do EXP-065 (operações, tetos, linhas perdidas, pessoas) para o B2, no
mesmo desenvolvimento. Só números.

Uso: ``python analisar.py``
"""

from __future__ import annotations

import sys

from base import SEEDS, WORK, from065, read_json, write_json


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    a065 = from065("analisar")
    run = a065.r059()
    _, _, dec = run.r057._support()
    alphabet = set(run._characters()[1:])
    reads = read_json(WORK / "leituras.json")
    out = {}
    for seed in SEEDS:
        for label in ("g", "d"):
            rows = reads[f"{seed}/{label}"]["dev"]
            pairs = [(r["id"], r["ref"], r["hyp"]) for r in rows]
            out[f"{seed}/{label}"] = a065.breakdown(pairs, dec.distance, alphabet)
            print(seed, label, out[f"{seed}/{label}"]["cer"], flush=True)
    write_json(WORK / "analise.json", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
