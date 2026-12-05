"""EXP-053 — testes com dados fictícios: polígono estendido para cima e para baixo, H1–H3 nos
limites e a escolha da folga. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-053-folga-no-poligono/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp053_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


geo = _load("geometry")
dec = _load("decide")


def test_expand_straight_rectangle():
    quad = [(0, 30), (100, 30), (100, 10), (0, 10)]
    assert geo.expand_quad(quad, 0.5) == [(0, 0), (100, 0), (100, 40), (0, 40)]


def test_expand_keeps_slant():
    slanted = [(10, 50), (210, 30), (210, 60), (10, 80)]
    assert geo.expand_quad(slanted, 0.5) == [(10, 35), (210, 15), (210, 75), (10, 95)]


def test_expand_zero_is_identity():
    slanted = [(210, 60), (10, 80), (10, 50), (210, 30)]
    assert geo.expand_quad(slanted, 0.0) == [(10, 50), (210, 30), (210, 60), (10, 80)]


def _runs(p0, p15, p30, p50, dense0=0.611, dense_best=0.551, omissions_best=0.399):
    def run(cer, dense, omissions):
        return {"cer": cer, "cer_densas": dense, "omissoes": omissions}

    runs = {
        "P0": run(p0, dense0, 0.51),
        "P15": run(p15, dense0, 0.51),
        "P30": run(p30, dense0, 0.51),
        "P50": run(p50, dense0, 0.51),
    }
    best = min(("P15", "P30", "P50"), key=lambda k: runs[k]["cer"])
    runs[best] = run(runs[best]["cer"], dense_best, omissions_best)
    return runs


def test_hypotheses_at_limits():
    h = dec.decide(_runs(0.5127, 0.5000, 0.4837, 0.4900, dense_best=0.5520, omissions_best=0.40))
    assert not h["H1"] and not h["H2"] and not h["H3"] and h["recorte"] == "P0"
    h = dec.decide(_runs(0.5127, 0.5000, 0.4827, 0.4900, dense_best=0.5510, omissions_best=0.3999))
    assert h["H1"] and h["H2"] and h["H3"] and h["melhor"] == "P30"


def test_smallest_margin_within_one_point():
    h = dec.decide(_runs(0.5127, 0.4628, 0.4527, 0.4600))
    assert h["melhor"] == "P30" and h["recorte"] == "P30"
    h = dec.decide(_runs(0.5127, 0.4627, 0.4527, 0.4600))
    assert h["recorte"] == "P15"
