"""EXP-062 — regras da descoberta, com dados fictícios."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "harness"
spec = importlib.util.spec_from_file_location("t062_regras", HERE / "regras.py")
regras = importlib.util.module_from_spec(spec)
sys.modules["t062_regras"] = regras
spec.loader.exec_module(regras)

A, P = regras.APPROVED, regras.PENDING


def test_license_table():
    c = regras.classify_license
    assert c("https://creativecommons.org/licenses/by-sa/4.0/", True) == (A, "CC BY-SA")
    assert c("CC BY 4.0", True) == (A, "CC BY")
    assert c("CC BY-NC-SA 4.0", True) == (A, "CC BY-NC-SA")
    assert c("Public domain", True) == (A, "domínio público")
    assert c("https://creativecommons.org/publicdomain/zero/1.0/", True) == (A, "CC0")
    assert c("PD-old-70", True) == (A, "domínio público")
    assert c("CC BY-NC-ND 3.0", True)[0] == P
    assert c("CC BY 4.0", False) == (P, "CC BY (só na coleção)")
    assert c("No known copyright restrictions", True)[0] == P
    assert c("non-commercial research only", True)[0] == P
    assert c("", True) == (P, "sem licença")
    assert c(None, True) == (P, "sem licença")
    assert c("All rights reserved", True)[0] == P


def test_min_people():
    assert regras.min_people(["Ana", "ana ", "Bia", None, "Desconhecido"], 99) == 2
    assert regras.min_people([None, "", "unknown"], 99) == 9
    assert regras.min_people([], 5) == 0


def test_useful_line_filters():
    ok = {"height": 40, "width": 400, "text": "casa azul"}
    assert regras.useful_line(**ok)
    assert not regras.useful_line(**{**ok, "height": 19})
    assert not regras.useful_line(**{**ok, "height": 201, "width": 2000})
    assert not regras.useful_line(**{**ok, "width": 119})
    assert not regras.useful_line(**{**ok, "text": "a1 b2"})


def _line(conf, h=40, w=400, text="casa azul"):
    return {"bbox": [0, 0, w, h], "text": text, "confidence": conf}


def test_printed_page_rule():
    hand = [_line(0.8), _line(0.99), _line(0.85), _line(0.7, h=10)]
    assert regras.useful_on_page(hand, 0.984) == 3
    printed = [_line(0.99), _line(0.999), _line(0.80)]
    assert regras.printed_page([x["confidence"] for x in printed], 0.984)
    assert regras.useful_on_page(printed, 0.984) == 0
    assert regras.useful_on_page([], 0.984) == 0
    assert regras.people_in_use(121, 0.1) == 12


def test_estimate_and_bootstrap():
    est = regras.estimate([10, 10, 10, 10], 200)
    assert est == {"media": 2000.0, "baixo": 2000.0, "alto": 2000.0}
    spread = regras.estimate([0, 20, 5, 15, 10, 30], 100)
    assert spread["baixo"] < spread["media"] < spread["alto"]
    assert regras.estimate([], 100)["media"] == 0.0


def _source(name, low, people, gb, situacao=A):
    return {"nome": name, "baixo": low, "pessoas": people, "gb": gb, "situacao": situacao}


def test_gate_at_the_limits():
    out = regras.gate([_source("a", 4000.0, 30, 10.0), _source("b", 2000.0, 20, 20.0)])
    assert (out["G1"], out["G2"], out["G3"], out["decisao"]) == (
        True,
        True,
        True,
        "propor_exp063_com_fontes",
    )


def test_gate_failures_and_pending_not_counted():
    pending = _source("fly", 50000.0, 500, 1.0, situacao=P)
    out = regras.gate([_source("a", 5999.9, 60, 1.0), pending])
    assert (out["G1"], out["decisao"], out["fontes"]) == (False, "coleta_encerrada", ["a"])
    assert regras.gate([_source("a", 7000.0, 49, 1.0)])["G2"] is False
    assert regras.gate([_source("a", 7000.0, 60, 30.01)])["G3"] is False
