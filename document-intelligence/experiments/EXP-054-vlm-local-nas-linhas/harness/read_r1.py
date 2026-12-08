"""EXP-054 — o R1 (EXP-048) lê as três amostras com a leitura do EXP-051 (o ``measure`` do EXP-031P)
e grava as leituras só em ``D:/Leitorum-DI/trabalho/exp-054`` (fora do Git). Imprime só o CER.
Ambiente do EXP-014 (``envs/ft``).

Uso: ``python read_r1.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-054")
MODEL = Path("D:/Leitorum-DI/modelos/exp-048/R1.pt")
SETS = ("autor", "bressay", "gnhk")

_READ051 = Path(__file__).resolve().parents[2] / "EXP-051-erro-por-tipo-de-palavra/harness/read.py"
_spec = importlib.util.spec_from_file_location("exp051_read", _READ051)
r051 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r051)
ev = r051.ev


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ev.torch.set_num_threads(4)
    ev.wait_ram(1.5e9)
    model, characters = ev.load()
    model.load_state_dict(ev.torch.load(MODEL, weights_only=True))
    ev.freeze_batchnorm(model)
    out = {}
    for name in SETS:
        items = json.loads((WORK / "medida" / f"{name}.json").read_text("utf-8"))
        out[name] = r051.read(model, characters, items)
        chars = sum(len(r["ref"]) for r in out[name])
        edits = sum(ev.align(r["ref"], r["hyp"])[0] for r in out[name])
        print(name, len(out[name]), "linhas, CER", round(edits / max(1, chars), 4), flush=True)
    (WORK / "leituras_r1.json").write_text(json.dumps(out, ensure_ascii=False), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
