"""Feature 140 do Leitorum: copia o leitor B2 (semente 1234, passada 2) do D: para o motor.

O arquivo fica fora do Git. A cópia passa por um arquivo temporário e só recebe o nome final depois
de conferido o SHA-256; se já houver uma cópia certa no destino, nada é feito.

Uso: ``python instalar_leitor.py <pasta do motor>``
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

SOURCE = Path("D:/Leitorum-DI/modelos/exp-066/onnx/B2-s1234-p2.onnx")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def install(source: Path, target: Path, expected: str) -> str:
    if target.is_file() and digest(target) == expected:
        return "já instalado"
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".tmp")
    try:
        shutil.copyfile(source, tmp)
        if digest(tmp) != expected:
            raise ValueError("SHA-256 do leitor não confere")
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)
    return "instalado"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    motor = Path(sys.argv[1]).resolve()
    reader = json.loads((motor / "config.json").read_text("utf-8"))["reader"]
    print(install(SOURCE, motor / reader["file"], reader["sha256"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
