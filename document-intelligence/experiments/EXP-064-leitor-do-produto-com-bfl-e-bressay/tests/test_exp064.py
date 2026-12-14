"""EXP-064 — ingestão com trava dos congelados, lista do B1, escolha de α/β e decisão. Só dados
fictícios."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(
        f"e064_{name}", HERE.parent / "harness" / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ingest = _load("ingerir_bressay")
prep = _load("preparar")
dec = _load("decodificar")
decide = _load("decide")


def test_only_training_pages_are_taken():
    names = [
        "bressay/data/lines/0001-001/0001-001-01-01.png",
        "bressay/data/lines/0001-001/0001-001-01-01.txt",
        "bressay/data/lines/0002-002/0002-002-01-01.png",
        "bressay/README.md",
    ]
    assert ingest.training_lines(names, {"0001-001"}) == [names[0]]
    assert ingest.page_of("0001-001-01-01") == "0001-001"


@pytest.mark.parametrize(
    "line",
    [("0009-009-01-01", "a"), ("0003-003-02-05", "b"), ("0004-004-01-01", "frozen-sha")],
)
def test_frozen_guard_stops_on_id_page_or_hash(line):
    frozen = {"ids": {"0009-009-01-01"}, "paginas": {"0003-003"}, "sha256": {"frozen-sha"}}
    with pytest.raises(ingest.FrozenClashError):
        ingest.frozen_guard([("0001-001-01-01", "ok"), line], frozen)
    ingest.frozen_guard([("0001-001-01-01", "ok")], frozen)


def test_b1_list_covers_every_person_and_only_approved():
    rows = [(f"b:{p}-{k}", f"p{p}") for p in range(50) for k in range(10)]
    chosen = prep.choose_bressay(rows, size=120)
    assert len(chosen) == 120
    assert {r[1] for r in rows if r[0] in set(chosen)} == {f"p{p}" for p in range(50)}
    assert prep.choose_bressay(rows, size=120) == chosen  # determinístico
    with pytest.raises(ValueError):
        prep.choose_bressay(rows, size=20)  # 20 linhas não cobrem 50 pessoas
    prep.only_approved({"a": "APPROVED"})
    with pytest.raises(ValueError):
        prep.only_approved({"a": "APPROVED", "b": "EXPERIMENT_ONLY"})


def test_alpha_beta_choice_uses_seed_mean():
    grid = {
        "R1p a=0.3 b=1.0": {"validacao": 0.20},
        "R1p-s4321 a=0.3 b=1.0": {"validacao": 0.22},
        "R1p a=0.5 b=2.0": {"validacao": 0.19},
        "R1p-s4321 a=0.5 b=2.0": {"validacao": 0.21},
        "B1 a=0.3 b=1.0": {"validacao": 0.01},
    }
    choice = dec.choose(grid, ("R1p", "R1p-s4321"))
    assert (choice["alpha"], choice["beta"], choice["semente_produto"]) == (0.5, 2.0, "R1p")


def _measures(values: dict[str, dict[str, float]]) -> dict:
    return {f"{cond}/d": {n: {"cer": c} for n, c in sets.items()} for cond, sets in values.items()}


DP = {"bressay": 0.211, "gnhk": 0.125, "autor": 0.534, "ldod": 0.385}


def _set(bressay, gnhk=0.12, autor=0.47, ldod=0.33):
    return {"bressay": bressay, "gnhk": gnhk, "autor": autor, "ldod": ldod}


def test_b1_wins_when_all_rules_pass():
    m = _measures(
        {
            "R1p": _set(0.165),
            "R1p-s4321": _set(0.167),
            "B1": _set(0.140),
            "B1-s4321": _set(0.142),
        }
    )
    h = decide.hypotheses(m, DP)
    assert h["H1"] and h["H2"] and h["H3"] and h["H4"]
    assert decide.candidate(h) == "B1"


def test_r1p_when_b1_hurts_the_author_or_gain_is_at_the_edge():
    m = _measures(
        {
            "R1p": _set(0.165),
            "R1p-s4321": _set(0.167),
            "B1": _set(0.140, autor=0.49),
            "B1-s4321": _set(0.142, autor=0.49),
        }
    )
    h = decide.hypotheses(m, DP)
    assert not h["H3"] and decide.candidate(h) == "R1p"
    # BRESSAY exatamente 1 ponto abaixo do Dp passa; 0,9 não
    assert decide.beats_site(_set(0.201), DP) and not decide.beats_site(_set(0.202), DP)


def test_one_seed_failing_alone_blocks_r1p():
    m = _measures(
        {
            "R1p": _set(0.180),
            "R1p-s4321": _set(0.205),  # média 0,1925 passa; a 2ª sozinha não
            "B1": _set(0.190, gnhk=0.13),
            "B1-s4321": _set(0.190, gnhk=0.13),
        }
    )
    h = decide.hypotheses(m, DP)
    assert h["H1"] and not h["H2"]
    assert decide.candidate(h) is None
