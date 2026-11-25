"""EXP-045 — testes com dados fictícios: linhas do GNHK a partir das palavras, sobreposição entre as
divisões, tamanho das listas e repasse dos argumentos ao treino. Rodar a partir de
``document-intelligence/``:
``uv run pytest experiments/EXP-045-bfl-sem-perder-o-ingles/tests -q``"""

from __future__ import annotations

import importlib.util
import types
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    """Nome próprio no ``sys.modules``: o EXP-044 também tem um ``run.py`` no mesmo pytest."""
    spec = importlib.util.spec_from_file_location(f"exp045_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gnhk = _load("gnhk")
prepare = _load("prepare")
run = _load("run")


def word(line_idx: int, x: int, text: str, kind: str = "H") -> dict:
    polygon = {"x0": x, "y0": 0, "x1": x + 10, "y1": 0, "x2": x + 10, "y2": 8, "x3": x, "y3": 8}
    return {"line_idx": line_idx, "polygon": polygon, "text": text, "type": kind}


def test_lines_group_order_and_filters():
    words = [
        word(0, 30, "teste"),
        word(0, 0, "Livro"),
        word(0, 15, "de"),
        word(1, 0, "Capitulo"),
        word(1, 20, "IMPRESSO", kind="P"),  # palavra impressa: a linha sai
        word(2, 0, "%math%"),  # marca especial: a linha sai
        word(3, 0, "um"),
    ]
    found, skipped = gnhk.lines(words)
    assert [line["idx"] for line in found] == [0, 3]
    assert found[0]["text"] == "Livro de teste"  # ordem horizontal, não a do arquivo
    assert skipped == 2
    assert len(found[0]["points"]) == 12  # 3 palavras × 4 cantos


def test_overlap_between_splits():
    train = ["train/", "train/eng_AF_001.jpg", "train/eng_AF_001.json", "train/eng_EU_002.jpg"]
    test = ["test/eng_AF_003.jpg", "test/eng_AF_003.json"]
    assert gnhk.overlap(train, test) == set()
    assert gnhk.overlap(train, test + ["test/eng_EU_002.jpg"]) == {"eng_EU_002"}


def test_list_sizes_and_rates():
    assert all(sum(parts.values()) == 8000 for parts in prepare.SIZES.values())
    assert prepare.SIZES["G1"]["gnhk"] == 2000 and prepare.SIZES["G2"]["gnhk"] == 4000
    assert prepare.LR["G3"] == "2.5e-5" and prepare.LR["G1"] == "5e-5"


def test_run_forwards_arguments_with_exp045_paths(monkeypatch):
    seen = {}

    def fake_load(name):
        seen["name"] = name
        seen["work"], seen["models"] = run.run044.WORK, run.run044.MODELS
        return types.SimpleNamespace(main=lambda rest: seen.setdefault("rest", rest) and 0)

    monkeypatch.setattr(run.run044, "_load", fake_load)
    run.main(["train", "--cond", "G3", "--lr", "2.5e-5"])
    assert seen["name"] == "train"
    assert seen["rest"] == ["--cond", "G3", "--lr", "2.5e-5"]
    assert seen["work"] == run.WORK and seen["models"] == run.MODELS
