"""EXP-045 — roda o ``train.py`` e o ``evaluate.py`` do EXP-031P pelo invólucro do EXP-044, com os
caminhos do EXP-045. Os argumentos (``--lr``, ``--seed``, ``--steps``) passam direto ao treino.
Ambiente do EXP-014 (``envs/ft``).

Uso:
    python run.py train --cond G1
    python run.py train --cond G3 --lr 2.5e-5
    python run.py evaluate --conds G1
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-045")
MODELS = Path("D:/Leitorum-DI/modelos/exp-045")

_RUN044 = Path(__file__).resolve().parents[2] / "EXP-044-portugues-perto-do-dominio/harness/run.py"
_spec = importlib.util.spec_from_file_location("exp044_run", _RUN044)
run044 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run044)


def main(argv: list[str] | None = None) -> int:
    run044.WORK, run044.MODELS = WORK, MODELS
    return run044.main(list(sys.argv[1:] if argv is None else argv))


if __name__ == "__main__":
    raise SystemExit(main())
