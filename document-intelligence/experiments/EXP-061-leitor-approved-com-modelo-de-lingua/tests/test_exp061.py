"""EXP-061 — regras de escolha e decisão, com números fictícios."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "harness"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


run = _load(HERE / "run.py", "t061_run")
dec = _load(HERE / "decide.py", "t061_decide")


def test_choose_uses_the_mean_of_seeds_and_breaks_ties():
    grid = {
        "s1234 a=0.5 b=2.0": {"validacao": 0.20, "validacao_gnhk": 0.01},
        "s4321 a=0.5 b=2.0": {"validacao": 0.22, "validacao_gnhk": 0.01},
        "s1234 a=0.3 b=2.0": {"validacao": 0.19, "validacao_gnhk": 0.90},
        "s4321 a=0.3 b=2.0": {"validacao": 0.23, "validacao_gnhk": 0.90},
        "s1234 a=0.8 b=1.0": {"validacao": 0.10, "validacao_gnhk": 0.01},  # falta a outra semente
    }
    out = run.choose(grid)
    assert (out["alpha"], out["beta"], out["cer"]) == (0.3, 2.0, 0.21)  # empate: menor α
    assert out["semente_produto"] == "s1234"
    assert out["borda"] is True  # α 0,3 é a borda de baixo


def test_choose_ignores_the_english_validation():
    grid = {
        "s1234 a=0.5 b=2.0": {"validacao": 0.20, "validacao_gnhk": 0.50},
        "s4321 a=0.5 b=2.0": {"validacao": 0.20, "validacao_gnhk": 0.50},
        "s1234 a=0.5 b=3.0": {"validacao": 0.21, "validacao_gnhk": 0.01},
        "s4321 a=0.5 b=3.0": {"validacao": 0.21, "validacao_gnhk": 0.01},
    }
    out = run.choose(grid)
    assert (out["alpha"], out["beta"], out["borda"]) == (0.5, 2.0, False)


def _measures(s1234, s4321):
    def cond(values):
        return {k: {"cer": v} for k, v in zip(("bressay", "gnhk", "autor"), values, strict=True)}

    return {"E1d-s1234": cond(s1234), "E1d-s4321": cond(s4321)}


DP = {"bressay": 0.211, "gnhk": 0.125, "autor": 0.534}


def test_decide_at_the_limits():
    out = dec.decide(_measures((0.201, 0.125, 0.5), (0.201, 0.125, 0.6)), DP)
    assert (out["H1"], out["H2"], out["H3"], out["decisao"]) == (True, True, True, "propor_feature")


def test_decide_one_seed_fails_alone():
    # média 0,200 passa; a semente 4321 sozinha (0,2011) fica a menos de 1 ponto
    out = dec.decide(_measures((0.1989, 0.12, 0.5), (0.2011, 0.12, 0.5)), DP)
    assert (out["H1"], out["H2"], out["H3"]) == (True, True, False)
    assert out["decisao"] == "depende_da_semente"
    assert out["por_semente"]["s4321"] == {"H1": False, "H2": True}


def test_decide_failures():
    assert dec.decide(_measures((0.2011, 0.1, 0.5), (0.2011, 0.1, 0.5)), DP)["H1"] is False
    out = dec.decide(_measures((0.15, 0.1251, 0.5), (0.15, 0.1251, 0.5)), DP)
    assert (out["H2"], out["decisao"]) == (False, "motor_fica")


def test_greedy_check_looks_at_bressay_and_gnhk_only():
    probs = _load(HERE / "probs.py", "t061_probs")
    ref = {"bressay": 0.287, "gnhk": 0.141, "autor": 0.563}
    ok = probs.greedy_check({"bressay": 0.281, "gnhk": 0.151, "autor": 0.54}, ref)
    assert ok["confere"] is True and ok["diferenca"]["autor"] == -0.023
    assert (
        probs.greedy_check({"bressay": 0.2759, "gnhk": 0.141, "autor": 0.56}, ref)["confere"]
        is False
    )
