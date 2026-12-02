"""EXP-050 — testes com dados fictícios: fator de redução, tamanho da linha reduzida, linha sem
redução apontando para a original e H1–H3 nos limites. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-050-medida-em-512-px/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

from PIL import Image

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp050_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prepare = _load("prepare")
decide = _load("decide")


def test_factor_never_enlarges():
    assert prepare.factor(2048, 512) == 0.25
    assert prepare.factor(512, 512) == 1.0
    assert prepare.factor(450, 512) == 1.0
    assert prepare.factor(512, 384) == 0.75


def test_reduced_size_and_minimum():
    assert prepare.reduced_size(400, 86, 0.25) == (100, 22)
    assert prepare.reduced_size(10, 2, 0.1) == (1, 1)


def test_item_without_reduction_keeps_original(tmp_path):
    original = tmp_path / "linha.png"
    Image.new("L", (200, 40), 255).save(original)
    item = {"id": "Livro de Teste-01", "image": str(original), "text": "Capítulo 1"}
    same = prepare.reduce_item(item, 1.0, tmp_path / "saida")
    assert same == item
    assert not (tmp_path / "saida").exists()
    smaller = prepare.reduce_item(item, 0.5, tmp_path / "saida")
    assert smaller["text"] == item["text"] and smaller["image"] != item["image"]
    with Image.open(smaller["image"]) as image:
        assert image.size == (100, 20)


def test_page_of_each_set():
    assert prepare.page_of("bressay", "0001-002-01-03") == "0001-002"
    assert prepare.page_of("gnhk", "eng_XX_001-l004") == "eng_XX_001"
    assert prepare.page_of("autor", "p99:L001") == "p99"


def cers(bressay: float, gnhk: float) -> dict:
    return {"bressay": {"cer": bressay}, "gnhk": {"cer": gnhk}, "autor": {"cer": 0.58}}


def test_hypotheses_at_the_limits():
    original = cers(0.2315, 0.1459)
    below = decide.decide(original, cers(0.2315 + 0.049, 0.1459 + 0.049))
    assert not below["H1"] and not below["H2"] and not below["H3"]
    assert below["decisao"] == "o tamanho não explica o autor"
    part = decide.decide(original, cers(0.2315 + 0.05, 0.1459))
    assert part["H1"] and not part["H2"] and not part["H3"]
    assert part["decisao"] == "o tamanho explica uma parte"
    most = decide.decide(original, cers(0.2315 + 0.17, 0.1459 + 0.05))
    assert most["H1"] and most["H2"] and most["H3"]
    assert most["decisao"] == "o tamanho explica a maior parte"
    almost = decide.decide(original, cers(0.2315 + 0.169, 0.1459))
    assert almost["H1"] and not almost["H2"]
