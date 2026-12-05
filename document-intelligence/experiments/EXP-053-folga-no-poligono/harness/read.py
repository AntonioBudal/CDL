"""EXP-053 — lê as 62 linhas do autor nos recortes P0, P15, P30 e P50 com C0 e R1, pela leitura do
EXP-051, e grava as leituras só em ``D:/Leitorum-DI/trabalho/exp-053`` (fora do Git). Imprime só o
CER. Ambiente do EXP-014 (``envs/ft``).

Uso: ``python read.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-053")
MODEL = Path("D:/Leitorum-DI/modelos/exp-048/R1.pt")
LEVELS = ("P0", "P15", "P30", "P50")

_READ051 = Path(__file__).resolve().parents[2] / "EXP-051-erro-por-tipo-de-palavra/harness/read.py"
_spec = importlib.util.spec_from_file_location("exp051_read", _READ051)
r051 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r051)
ev = r051.ev


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ev.torch.set_num_threads(4)
    out = {}
    for cond in ("C0", "R1"):
        ev.wait_ram(1.5e9)
        model, characters = ev.load()
        if cond == "R1":
            model.load_state_dict(ev.torch.load(MODEL, weights_only=True))
        ev.freeze_batchnorm(model)
        out[cond] = {}
        for level in LEVELS:
            items = json.loads((WORK / level / "autor.json").read_text(encoding="utf-8"))
            rows = r051.read(model, characters, items)
            out[cond][level] = rows
            chars = sum(len(r["ref"]) for r in rows)
            edits = sum(ev.align(r["ref"], r["hyp"])[0] for r in rows)
            print(cond, level, "CER", round(edits / max(1, chars), 4), flush=True)
    (WORK / "leituras.json").write_text(json.dumps(out, ensure_ascii=False), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
