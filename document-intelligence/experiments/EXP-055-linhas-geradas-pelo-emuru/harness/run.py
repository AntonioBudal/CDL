"""EXP-055 — roda o ``train.py`` e o ``evaluate.py`` do EXP-031P pelo invólucro do EXP-044, com os
caminhos do EXP-055, e lê as 62 linhas do autor no recorte A2 (EXP-052) com cada leitor treinado
(``autor-a2.json``, só números). Ambiente do EXP-014 (``envs/ft``).

Uso:
    python run.py train --cond E1 --lr 2.5e-5
    python run.py evaluate --conds E1,F1
    python run.py autor --conds E1,F1
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-055")
MODELS = Path("D:/Leitorum-DI/modelos/exp-055")
AUTHOR_A2 = Path("D:/Leitorum-DI/trabalho/exp-052/A2/autor.json")
EXPERIMENTS = Path(__file__).resolve().parents[2]


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def author(conds: list[str]) -> int:
    r051 = _module(EXPERIMENTS / "EXP-051-erro-por-tipo-de-palavra/harness/read.py", "exp051_read")
    ev = r051.ev
    ev.torch.set_num_threads(4)
    out_path = WORK / "autor-a2.json"
    out = json.loads(out_path.read_text("utf-8")) if out_path.is_file() else {}
    for cond in conds:
        ev.wait_ram(1.5e9)
        model, characters = ev.load()
        model.load_state_dict(ev.torch.load(MODELS / f"{cond}.pt", weights_only=True))
        ev.freeze_batchnorm(model)
        items = json.loads(AUTHOR_A2.read_text("utf-8"))
        rows = r051.read(model, characters, items)
        chars = sum(len(r["ref"]) for r in rows)
        edits = sum(ev.align(r["ref"], r["hyp"])[0] for r in rows)
        out[cond] = {"linhas": len(rows), "cer": round(edits / max(1, chars), 4)}
        print(cond, json.dumps(out[cond]), flush=True)
    out_path.write_text(json.dumps(out, indent=1), "utf-8")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[0] == "autor":
        return author(argv[argv.index("--conds") + 1].split(","))
    run044 = _module(
        EXPERIMENTS / "EXP-044-portugues-perto-do-dominio/harness/run.py", "exp044_run"
    )
    run044.WORK, run044.MODELS = WORK, MODELS
    return run044.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
