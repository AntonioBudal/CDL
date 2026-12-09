"""EXP-058 — testes com dados fictícios: busca com pontuação, escolha da língua por linha, escolha
da grade e H1–H3 nos limites. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-058-modelo-de-lingua-bilingue/tests -q``"""

from __future__ import annotations

import importlib.util
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "harness"
EXPERIMENTS = Path(__file__).resolve().parents[2]
EXP057 = EXPERIMENTS / "EXP-057-modelo-de-lingua-na-decodificacao" / "harness"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


lm = _load(EXP057 / "lm.py", "t058_lm")
beam = _load(EXP057 / "beam.py", "t058_beam")
scored = _load(HERE / "scored.py", "t058_scored")
dec = _load(HERE / "decide.py", "t058_decide")


# --- busca com pontuação --------------------------------------------------------------------------


def _random_frames(rng: random.Random, length: int, letters: str):
    frames = []
    for _ in range(length):
        weights = [rng.random() for _ in range(len(letters) + 1)]
        total = sum(weights)
        frames.append(
            (
                weights[0] / total,
                [(c, w / total) for c, w in zip(letters, weights[1:], strict=True)],
            )
        )
    return frames


def test_scored_reads_like_exp057_beam():
    rng = random.Random(58)
    model = lm.CharLM(3, list("abc "))
    model.fit(["abc cab bca abc", "cab abc"])
    for _ in range(30):
        frames = _random_frames(rng, rng.randint(1, 9), "abc")
        for model_, alpha, beta in ((None, 0.0, 0.0), (model, 0.5, 1.0), (model, 1.2, 0.0)):
            text, _ = scored.prefix_beam_scored(frames, model_, alpha, beta, 4)
            assert text == beam.prefix_beam(frames, model_, alpha, beta, 4)


def test_scored_score_by_hand():
    # "a" vem de a·a (0,6·0,5), a·branco (0,6·0,5) e branco·a (0,4·0,5): 0,3 + 0,3 + 0,2 = 0,8
    frames = [(0.4, [("a", 0.6)]), (0.5, [("a", 0.5)])]
    text, score = scored.prefix_beam_scored(frames, None, 0.0, 0.0, 8)
    assert text == "a"
    assert math.isclose(score, math.log(0.8))
    text, score = scored.prefix_beam_scored(frames, None, 0.0, 2.0, 8)
    assert math.isclose(score, math.log(0.8) + 2.0)


def test_select_keeps_the_model_that_explains_the_line():
    frames = [(0.1, [("a", 0.45), ("b", 0.45)]), (0.1, [("a", 0.45), ("b", 0.45)])]
    knows = lm.CharLM(3, list("abc "))
    knows.fit(["ab ab ab ab ab ab ab ab"])
    other = lm.CharLM(3, list("abc "))
    other.fit(["c c c c c c c c"])
    text, name, scores = scored.select(frames, {"P": other, "E": knows}, 1.0, 1.0, 8)
    assert (text, name) == ("ab", "E")
    assert scores["E"] > scores["P"]


def test_select_tie_keeps_first_model():
    frames = [(0.2, [("a", 0.8)])]
    text, name, _ = scored.select(frames, {"P": None, "E": None}, 0.0, 0.0, 8)
    assert (text, name) == ("a", "P")


# --- escolha da grade -----------------------------------------------------------------------------


def test_choose_lowest_cer_then_lowest_alpha_then_beta():
    grid = {
        "P a=0.3 b=1.0": {"cer": 0.20},
        "P a=0.5 b=2.0": {"cer": 0.15},
        "P a=0.8 b=1.0": {"cer": 0.15},
        "P a=0.5 b=1.0": {"cer": 0.15},
        "M a=0.3 b=1.0": {"cer": 0.10},
    }
    best = dec.choose(grid, "P", (1.0, 2.0, 3.0))
    assert best == {"alpha": 0.5, "beta": 1.0, "cer": 0.15, "borda": False}


def test_choose_marks_edge():
    grid = {"M a=0.3 b=5.0": {"cer": 0.1}, "M a=0.3 b=4.0": {"cer": 0.2}}
    assert dec.choose(grid, "M", (4.0, 5.0))["borda"] is True


# --- decisão --------------------------------------------------------------------------------------


def _runs(p, g, s, m):
    """(bressay, gnhk, autor) por condição."""

    def cond(values):
        return {k: {"cer": v} for k, v in zip(("bressay", "gnhk", "autor"), values, strict=True)}

    return {"P": cond(p), "G": cond(g), "S": cond(s), "M": cond(m)}


def test_decide_at_the_limits_passes():
    runs = _runs(
        p=(0.150, 0.160, 0.460),
        g=(0.230, 0.146, 0.513),
        s=(0.155, 0.146, 0.470),
        m=(0.170, 0.140, 0.460),
    )
    result = dec.decide(runs)
    assert result["S"] == {"H1": True, "H2": True, "H3": True}
    assert result["M"]["H1"] is False
    assert result["decisao"] == "receita_unica"
    assert result["candidato"] == "S"


def test_decide_just_past_the_limits_fails():
    runs = _runs(
        p=(0.150, 0.160, 0.460),
        g=(0.230, 0.146, 0.513),
        s=(0.1551, 0.1461, 0.4701),
        m=(0.1551, 0.1461, 0.4701),
    )
    result = dec.decide(runs)
    assert result["S"] == {"H1": False, "H2": False, "H3": False}
    assert result["decisao"] == "so_portugues"
    assert result["candidato"] is None


def test_decide_both_pass_keeps_lower_mean():
    runs = _runs(
        p=(0.150, 0.160, 0.460),
        g=(0.230, 0.146, 0.513),
        s=(0.152, 0.140, 0.460),
        m=(0.151, 0.139, 0.460),
    )
    result = dec.decide(runs)
    assert result["decisao"] == "receita_unica"
    assert result["candidato"] == "M"
