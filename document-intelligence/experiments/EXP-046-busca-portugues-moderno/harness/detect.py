"""EXP-046 — detecta e lê as linhas das páginas da amostra com o pipeline do produto, pelo
``bfl_detect.py`` do EXP-044 sem alteração: só troca a pasta de trabalho. Roda no **ambiente do
motor**. Retomável.

Uso: ``python detect.py D:/Leitorum-DI/amostras/exp-046/fly``
Lê ``<pasta>/paginas/*.jpg``; grava ``<pasta>/deteccao/<página>.json``.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_DETECT = (
    Path(__file__).resolve().parents[2] / "EXP-044-portugues-perto-do-dominio/harness/bfl_detect.py"
)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    spec = importlib.util.spec_from_file_location("exp044_bfl_detect", _DETECT)
    detect = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(detect)
    detect.BFL = Path(args[0])
    return detect.main(args[1:])


if __name__ == "__main__":
    raise SystemExit(main())
