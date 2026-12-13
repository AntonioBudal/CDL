"""EXP-063 — modelo de tempo de revisão (§4 da spec). Só dados fictícios."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(
        f"e063_{name}", HERE.parent / "harness" / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tempo = _load("tempo")


def test_right_draft_costs_reading_and_enter():
    ref = "casa azul"
    assert tempo.line_seconds(ref, ref) == pytest.approx(1.35 + 0.05 * 9 + 0.28)


def test_one_wrong_stretch():
    # uma troca de letra: apontar + decidir + apagar e digitar (2 teclas) + Enter
    ref, hyp = "casa azul", "casa azal"
    read = 1.35 + 0.05 * 9
    assert tempo.line_seconds(ref, hyp) == pytest.approx(read + 1.1 + 1.35 + 2 * 0.28 + 0.28)


def test_two_wrong_stretches_and_missing_text():
    ref, hyp = "casa azul bonita", "cosa azul bonit"
    read = 1.35 + 0.05 * len(ref)
    fix = 2 * (1.1 + 1.35) + (2 + 1) * 0.28  # troca (2 teclas) e falta de uma letra (1 tecla)
    assert tempo.edit_runs(ref, hyp) == [2, 1]
    assert tempo.line_seconds(ref, hyp) == pytest.approx(read + fix + 0.28)


def test_bad_draft_is_retyped():
    ref, hyp = "casa azul", "xyz"
    read = 1.35 + 0.05 * 9
    assert tempo.line_seconds(ref, hyp) == pytest.approx(read + 1.35 + 0.28 * 9 + 0.28)


def test_pace_and_queue_half():
    lines = [
        {"ref": "casa", "hyp": "casa", "conf": 0.9},
        {"ref": "casa", "hyp": "xxxx", "conf": 0.1},
        {"ref": "mesa", "hyp": "mesa", "conf": 0.8},
        {"ref": "mesa", "hyp": "mesa", "conf": 0.7},
    ]
    one = 1.35 + 0.05 * 4 + 0.28
    assert tempo.pace(lines[:1]) == pytest.approx(3600 / one)
    half = tempo.queue_half(lines)
    assert [x["conf"] for x in half] == [0.9, 0.8]
    assert tempo.pace([]) == 0.0


decide = _load("decide")


def _m(pace_half, pace, accents):
    return {"por_hora_metade": pace_half, "por_hora": pace, "acentos": accents}


def test_gate_and_h2():
    measures = {
        "P0": {"ldod": _m(200, 100, 0.5), "validacao": _m(200, 100, 0.5)},
        "P1": {"ldod": _m(320, 120, 0.4), "validacao": _m(220, 115, 0.5)},
    }
    r1 = decide.h1(measures)
    assert r1 == {"melhor": "P1", "por_hora_metade": 320, "confirmada": True}
    assert decide.decide(r1) == "propor_exp064_com_fonte"
    assert decide.decide({"confirmada": False}) == "rotulador_fica_no_prototipo"
    assert decide.h2(measures)["confirmada"] is True
    measures["P1"]["validacao"]["acentos"] = 0.6
    assert decide.h2(measures)["confirmada"] is False


def test_h3_needs_enough_lines():
    model = {f"f:{k}": 10.0 for k in range(40)}
    few = [{"item": f"f:{k}", "segundos": 12.0} for k in range(10)]
    assert decide.h3(few, model)["situacao"] == "nao_medida"
    many = [{"item": f"f:{k}", "segundos": 12.0} for k in range(40)]
    assert decide.h3(many, model)["situacao"] == "confirmada"
    slow = [{"item": f"f:{k}", "segundos": 14.0} for k in range(40)]
    assert decide.h3(slow, model)["situacao"] == "refutada"
