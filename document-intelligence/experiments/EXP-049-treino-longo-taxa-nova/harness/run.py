"""EXP-049 — roda o ``train.py`` e o ``evaluate.py`` do EXP-031P pelo invólucro do EXP-044, com os
caminhos do EXP-049. No treino, envolve o ``torch.save`` só neste processo: quando o ponto de
retomada cai num passo múltiplo de 392, grava também os pesos como ``{cond}-{passo}.pt``. O
``train.py`` não muda. Ambiente do EXP-014 (``envs/ft``).

Uso:
    python run.py train --cond T-s1234 --steps 1568 --lr 2.5e-5 --ckpt-every 49
    python run.py evaluate --conds T-s1234-392
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-049")
MODELS = Path("D:/Leitorum-DI/modelos/exp-049")
EVERY = 392

_RUN044 = Path(__file__).resolve().parents[2] / "EXP-044-portugues-perto-do-dominio/harness/run.py"
_spec = importlib.util.spec_from_file_location("exp044_run", _RUN044)
run044 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run044)


def wrap_save(save, models: Path, cond: str, every: int = EVERY):
    """Devolve um ``save`` que, além de gravar o que pediram, copia os pesos de todo ponto de
    retomada (dicionário com ``model`` e ``step``) num passo múltiplo de ``every``."""

    def wrapped(obj, path, *args, **kwargs):
        result = save(obj, path, *args, **kwargs)
        if isinstance(obj, dict) and "model" in obj and obj.get("step", 0) % every == 0:
            if obj["step"]:
                save(obj["model"], Path(models) / f"{cond}-{obj['step']}.pt")
        return result

    return wrapped


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    run044.WORK, run044.MODELS = WORK, MODELS
    if argv and argv[0] == "train":
        import torch

        cond = argv[argv.index("--cond") + 1]
        MODELS.mkdir(parents=True, exist_ok=True)
        torch.save = wrap_save(torch.save, MODELS, cond)
    return run044.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
