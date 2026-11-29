"""EXP-048 — testes com números fictícios: treinos novos, média por condição, diferença entre
sementes, H1–H4 e a regra de decisão. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-048-g1-taxa-menor/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp048_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prepare = _load("prepare")
decide = _load("decide")


def run(bressay: float, gnhk: float, accents: float, author: float) -> dict:
    return {
        "bressay": {"cer": bressay, "wer": 0.6, "accent_error": accents},
        "gnhk": {"cer": gnhk, "wer": 0.5, "accent_error": None},
        "autor": {"cer": author, "wer": 0.9, "accent_error": 0.8},
    }


def test_new_runs():
    assert prepare.RUNS == {
        "G1-s4321": {"lr": "5e-5", "seed": 4321},
        "R1": {"lr": "2.5e-5", "seed": 1234},
        "R1-s4321": {"lr": "2.5e-5", "seed": 4321},
    }


def test_mean_and_spread():
    out = decide.summarize(run(0.23, 0.15, 0.36, 0.58), run(0.25, 0.16, 0.38, 0.60))
    assert out["media"]["bressay"]["cer"] == 0.24
    assert out["media"]["gnhk"]["accent_error"] is None
    assert out["diferenca_entre_sementes"]["bressay"] == 0.02
    assert out["diferenca_entre_sementes"]["autor"] == 0.02


def test_adopt_when_accents_recover():
    g1 = decide.summarize(run(0.233, 0.150, 0.366, 0.581), run(0.243, 0.152, 0.376, 0.591))
    r1 = decide.summarize(run(0.238, 0.140, 0.320, 0.580), run(0.244, 0.144, 0.330, 0.590))
    verdict = decide.decide(g1["media"], r1["media"])
    assert verdict["H1"] and verdict["H2"] and verdict["H4"]
    assert not verdict["H3"]
    assert verdict["decisao"] == "adotar 2,5e-5"


def test_keep_when_portuguese_costs():
    g1 = decide.summarize(run(0.233, 0.150, 0.366, 0.581), run(0.243, 0.152, 0.376, 0.591))
    # acentos e autor melhoram, mas o BRESSAY sobe mais de 1 ponto (H4 falha)
    r1 = decide.summarize(run(0.252, 0.140, 0.300, 0.540), run(0.256, 0.144, 0.310, 0.550))
    verdict = decide.decide(g1["media"], r1["media"])
    assert verdict["H2"] and verdict["H3"] and not verdict["H4"]
    assert verdict["decisao"] == "manter 5e-5"


def test_keep_when_rule_fails():
    g1 = decide.summarize(run(0.233, 0.150, 0.366, 0.581), run(0.243, 0.152, 0.376, 0.591))
    r1 = decide.summarize(run(0.238, 0.175, 0.300, 0.540), run(0.244, 0.175, 0.310, 0.550))
    verdict = decide.decide(g1["media"], r1["media"])
    assert not verdict["H1"]
    assert verdict["decisao"] == "manter 5e-5"
