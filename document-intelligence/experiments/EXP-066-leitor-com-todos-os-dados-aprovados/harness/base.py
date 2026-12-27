"""EXP-066 — caminhos, constantes e carga dos módulos dos experimentos anteriores."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
DI = EXPERIMENTS.parent
FT = Path(
    "C:/Users/User/caderno/document-intelligence/experiments/EXP-014/envs/ft/.venv/Scripts/python.exe"
)
WORK = Path("D:/Leitorum-DI/trabalho/exp-066")
MODELS = Path("D:/Leitorum-DI/modelos/exp-066")
TRABALHO = WORK.parent
EXPORT = HERE.parent / "export.json"
HARNESS065 = EXPERIMENTS / "EXP-065-onde-erra-o-b1-e-texto-do-bressay" / "harness"

SEEDS = ("B2-s1234", "B2-s4321")
BATCH = 16
PASS_STEPS = 2250
MAX_PASSES = 3
VAL_SETS = ("validacao", "validacao_gnhk")
TEST_SETS = ("bressay", "gnhk", "autor", "ldod")
MOTOR_ALPHA, MOTOR_BETA = 0.3, 2.0


def load(path: Path, name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def from065(name: str):
    """Um módulo do EXP-065. Ele importa ``comum`` e ``construir`` pelo nome; a pasta vai no fim do
    caminho para não esconder os módulos daqui."""
    if str(HARNESS065) not in sys.path:
        sys.path.append(str(HARNESS065))
    return load(HARNESS065 / f"{name}.py", f"exp065_{name}")


def read_json(path: Path):
    return json.loads(path.read_text("utf-8"))


def write_json(path: Path, data, indent: int | None = 1) -> None:
    """Grava inteiro ou nada: uma queda no meio não deixa arquivo pela metade."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    text = json.dumps(data, indent=indent, ensure_ascii=False) + "\n"
    tmp.write_text(text, "utf-8", newline="\n")
    os.replace(tmp, path)
