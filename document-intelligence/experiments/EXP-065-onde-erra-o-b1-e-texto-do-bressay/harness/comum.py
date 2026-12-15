"""EXP-065 — caminhos e carga dos módulos dos experimentos anteriores. Python puro."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
DI = EXPERIMENTS.parent
DI_MAIN = Path("C:/Users/User/caderno/document-intelligence")
WORK = Path("D:/Leitorum-DI/trabalho/exp-065")
WORK064 = Path("D:/Leitorum-DI/trabalho/exp-064")
MODELS064 = Path("D:/Leitorum-DI/modelos/exp-064")
EXPORT064 = EXPERIMENTS / "EXP-064-leitor-do-produto-com-bfl-e-bressay" / "export.json"
VAL_OFFICIAL = DI_MAIN / "dataset/processed/exp-014/val.json"
FROZEN_VAL = DI / "splits" / "validacao-v1.json"
SEEDS = ("B1", "B1-s4321")
CONDITIONS = ("D", "K1", "K2")
TEST_SETS = ("bressay", "gnhk", "autor", "ldod")
MEMORY_LIMIT_MB = 300.0
PAGE_LIMIT_S = 2.0
PAGE_LINES = 30


def load(path: Path, name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def r059():
    """O ``run.py`` do EXP-059 (registra o ``exp057_lm`` de que os pickles precisam)."""
    return load(EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/run.py", "r059")


def read_json(path: Path):
    return json.loads(path.read_text("utf-8"))


def write_json(path: Path, data, indent: int | None = 1) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=indent, ensure_ascii=False), "utf-8")


def page_of(line_id: str) -> str:
    """``0212-004-01-01`` → ``0212-004`` (no BRESSAY, uma página é uma pessoa)."""
    return line_id.rsplit("-", 2)[0]
