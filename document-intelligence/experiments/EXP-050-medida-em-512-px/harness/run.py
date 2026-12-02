"""EXP-050 — roda o ``evaluate.py`` do EXP-031P pelo invólucro do EXP-044, sem alterá-los, com a
medida reduzida de um nível e os modelos do EXP-048 (R1). Ambiente do EXP-014 (``envs/ft``).

Uso: ``python run.py evaluate --nivel 512 --conds C0,R1``
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-050")
MODELS = Path("D:/Leitorum-DI/modelos/exp-048")

_RUN044 = Path(__file__).resolve().parents[2] / "EXP-044-portugues-perto-do-dominio/harness/run.py"
_spec = importlib.util.spec_from_file_location("exp044_run", _RUN044)
run044 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run044)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    at = argv.index("--nivel")
    level = argv[at + 1]
    del argv[at : at + 2]
    run044.WORK, run044.MODELS = WORK / f"n{level}", MODELS
    return run044.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
