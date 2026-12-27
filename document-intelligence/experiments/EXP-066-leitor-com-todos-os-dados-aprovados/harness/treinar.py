"""EXP-066 — roda o ``train.py`` do EXP-031P até o fim de uma passada e para, com a cópia de
retomada no lugar. O ``train.py`` não muda: ele é sempre chamado com o total de passos (6.750), e o
``torch.save``, envolvido só neste processo, guarda os pesos no fim da passada e interrompe o laço.
A cópia de retomada é gravada de forma atômica. Ambiente do EXP-014 (``envs/ft``).

Uso: ``python treinar.py B2-s1234 1`` (condição e passada)
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from base import EXPERIMENTS, MAX_PASSES, MODELS, PASS_STEPS, WORK, load


class PassDone(Exception):  # noqa: N818 — não é um erro: a passada terminou
    pass


def wrap_save(save, models: Path, cond: str, stop: int, number: int):
    def atomic(obj, path: Path) -> None:
        tmp = path.with_name(path.name + ".tmp")
        save(obj, tmp)
        os.replace(tmp, path)

    def wrapped(obj, path, *args, **kwargs):
        path = Path(path)
        if not (isinstance(obj, dict) and "step" in obj and "model" in obj):
            return save(obj, path, *args, **kwargs)
        step = obj["step"]
        if step > stop:
            raise RuntimeError(f"a retomada está no passo {step}, além da passada {number}")
        if step == stop:  # os pesos primeiro: uma queda entre os dois refaz só os últimos passos
            atomic(obj["model"], models / f"{cond}-p{number}.pt")
            info = {"cond": cond, "passada": number, "passos": step, "log": obj["log"]}
            (models / f"{cond}-p{number}.json").write_text(json.dumps(info, indent=1), "utf-8")
        atomic(obj, path)
        if step == stop:
            raise PassDone
        return None

    return wrapped


def main(argv: list[str] | None = None) -> int:
    cond, number = argv if argv is not None else sys.argv[1:]
    number = int(number)
    sys.stdout.reconfigure(encoding="utf-8")
    if not 1 <= number <= MAX_PASSES:
        raise SystemExit("passada fora da spec")
    if (MODELS / f"{cond}-p{number}.pt").is_file():
        print(f"{cond} passada {number}: já feita")
        return 0
    if number > 1 and not (MODELS / f"{cond}.ckpt").is_file():
        raise SystemExit(f"sem cópia de retomada para a passada {number}")
    import torch

    MODELS.mkdir(parents=True, exist_ok=True)
    run044 = load(EXPERIMENTS / "EXP-044-portugues-perto-do-dominio/harness/run.py", "run044")
    run044.WORK, run044.MODELS = WORK, MODELS
    torch.save = wrap_save(torch.save, MODELS, cond, PASS_STEPS * number, number)
    seed = cond.rsplit("-s", 1)[1]
    steps = str(PASS_STEPS * MAX_PASSES)
    try:
        run044.main(["train", "--cond", cond, "--steps", steps, "--lr", "2.5e-5", "--seed", seed])
    except PassDone:
        print(f"{cond} passada {number}: pronta", flush=True)
        return 0
    raise SystemExit("o treino terminou sem fechar a passada")


if __name__ == "__main__":
    raise SystemExit(main())
