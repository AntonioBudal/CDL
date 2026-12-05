"""EXP-052 — testes com dados fictícios: ordem dos pontos do polígono, tamanho do retângulo
endireitado, fração do polígono no retângulo reto e H1–H3 nos limites. Rodar a partir de
``document-intelligence/``:
``uv run pytest experiments/EXP-052-recorte-das-linhas-do-autor/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp052_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


geo = _load("geometry")
dec = _load("decide")

# quadrilátero inclinado: sobe 20 px em 200 px de largura, 30 px de altura
SLANTED = [(10, 50), (210, 30), (210, 60), (10, 80)]


def test_order_quad_any_input_order():
    for rotation in range(4):
        shuffled = SLANTED[rotation:] + SLANTED[:rotation]
        assert geo.order_quad(shuffled) == SLANTED
        assert geo.order_quad(list(reversed(shuffled))) == SLANTED


def test_rect_size_uses_longest_sides():
    quad = [(0, 0), (100, 0), (104, 20), (0, 24)]
    assert geo.rect_size(quad) == (104, 24)
    w, h = geo.rect_size(SLANTED)
    assert (w, h) == (201, 30)


def test_fill_ratio():
    assert geo.fill_ratio([(0, 0), (10, 0), (10, 10), (0, 10)]) == 1.0
    assert geo.fill_ratio([(5, 0), (10, 5), (5, 10), (0, 5)]) == 0.5


def _runs(a0, a1, a2, dense0, dense2, omissions2):
    return {
        "A0": {"cer": a0, "cer_densas": dense0, "omissoes": 0.56},
        "A1": {"cer": a1, "cer_densas": dense0, "omissoes": 0.56},
        "A2": {"cer": a2, "cer_densas": dense2, "omissoes": omissions2},
    }


def test_hypotheses_at_limits():
    h = dec.decide(_runs(0.5775, 0.5775, 0.5285, 0.7212, 0.6222, 0.40))
    assert not (h["H1"] or h["H2"] or h["H3"]) and h["recorte"] == "A0"
    h = dec.decide(_runs(0.5775, 0.5775, 0.5275, 0.7212, 0.6212, 0.399))
    assert h["H1"] and h["H2"] and h["H3"] and h["recorte"] == "A2"


def test_a1_only_when_a2_fails():
    h = dec.decide(_runs(0.5775, 0.5275, 0.5775, 0.7212, 0.7212, 0.56))
    assert not h["H1"] and h["recorte"] == "A1"
    h = dec.decide(_runs(0.5775, 0.4000, 0.5275, 0.7212, 0.7212, 0.56))
    assert h["recorte"] == "A2"
