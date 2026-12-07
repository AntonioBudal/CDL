"""EXP-056 — testes com dados fictícios: estilos longos, teto por frase, piloto por acento e a nova
tentativa. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-056-emuru-com-parada/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp056_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


inputs = _load("prepare_inputs")
gen = _load("gen")


def _row(item: str, photo: str, width: int, height: int = 64, text: str = "linha de teste"):
    return {"item_id": item, "writer": photo, "text": text, "width": width, "height": height}


# --- estilos longos -------------------------------------------------------------------------------


def test_long_styles_respect_both_limits():
    rows = [
        _row("a1", "fa", 383),
        _row("a2", "fa", 384),
        _row("b1", "fb", 768),
        _row("b2", "fb", 769),
        _row("c1", "fc", 300),
        _row("d1", "fd", 1000),
    ]
    picked = inputs.pick_long_styles(rows, "s")
    assert [p["item_id"] for p in picked] == ["a2", "b1"]


def test_long_styles_one_per_photo_scaled_and_text_required():
    rows = [
        _row("a1", "fa", 200, height=32),  # 400 px a 64 px de altura
        _row("a2", "fa", 250, height=32),  # 500 px
        _row("b1", "fb", 500, text="  "),
        _row("c1", "fc", 500, text=None),
    ]
    picked = inputs.pick_long_styles(rows, "s")
    assert len(picked) == 1 and picked[0]["writer"] == "fa"
    assert picked == inputs.pick_long_styles(rows, "s")


# --- teto por frase -------------------------------------------------------------------------------


def test_token_cap():
    assert inputs.token_cap("a") == 16
    assert inputs.token_cap("x" * 37) == 163
    assert inputs.token_cap("x" * 200) == 256


# --- piloto por acento ----------------------------------------------------------------------------


def test_pilot_split_in_order_without_repeats():
    texts = []
    for i in range(100):
        texts.append(f"ação {i}" if i % 3 == 0 else f"casa {i}")
    picked = inputs.pilot_split(texts, 5)
    assert len(picked) == 10 and len(set(picked)) == 10
    assert picked == sorted(picked)
    accented = [i for i in picked if inputs.has_accent(texts[i])]
    plain = [i for i in picked if not inputs.has_accent(texts[i])]
    assert accented == [0, 3, 6, 9, 12]
    assert plain == [1, 2, 4, 5, 7]


def test_has_accent():
    assert inputs.has_accent("Ação") and inputs.has_accent("JÁ")
    assert not inputs.has_accent("casa de teste")


# --- nova tentativa -------------------------------------------------------------------------------


class _Img:
    def __init__(self, width: int):
        self.width = width


def _fake(outcomes: dict[str, tuple[int, bool, float]]):
    calls = []

    def run(index: int, style: str):
        calls.append((index, style))
        width, stopped, seconds = outcomes[style]
        return _Img(width), stopped, seconds

    return run, calls


def test_attempts_stops_at_first():
    run, calls = _fake({"s1": (300, True, 10.0), "s2": (300, True, 5.0), "s3": (300, True, 5.0)})
    out = gen.attempts(run, ["s1", "s2", "s3"])
    assert out["parou"] and out["tentativas"] == 1 and out["estilo"] == "s1"
    assert out["s"] == 10.0 and calls == [(0, "s1")]


def test_attempts_stops_at_third_time_summed():
    run, calls = _fake({"s1": (2000, False, 20.0), "s2": (4, True, 3.0), "s3": (400, True, 7.5)})
    out = gen.attempts(run, ["s1", "s2", "s3"])
    assert out["parou"] and out["tentativas"] == 3 and out["estilo"] == "s3"
    assert out["image"].width == 400
    assert out["s"] == 30.5 and [c[0] for c in calls] == [0, 1, 2]


def test_attempts_never_stops():
    run, calls = _fake({"s1": (900, False, 9.0), "s2": (900, False, 9.0), "s3": (900, False, 9.0)})
    out = gen.attempts(run, ["s1", "s2", "s3"])
    assert not out["parou"] and out["tentativas"] == 3 and out["estilo"] is None
    assert out["image"] is None and out["s"] == 27.0 and len(calls) == 3


# --- descrição do piloto --------------------------------------------------------------------------

steps = _load("steps")


def test_describe_pilot_groups_and_attempts():
    frases = [
        {"id": "a", "pilot": True, "acento": True},
        {"id": "b", "pilot": True, "acento": False},
        {"id": "c", "pilot": True, "acento": False},
        {"id": "d", "pilot": False, "acento": False},
    ]
    log = {
        "a": {"parou": True, "tentativas": 1},
        "b": {"parou": True, "tentativas": 3},
        "c": {"parou": False, "tentativas": 3},
        "d": {"parou": True, "tentativas": 1},
    }
    pilot = {"cer_por_linha": {"a": 0.1, "b": 0.3, "c": 1.0}}
    out = steps.describe_pilot(pilot, frases, log)
    assert out["com_acento"] == {"linhas": 1, "cer_mediano": 0.1, "falhas": 0}
    assert out["sem_acento"] == {"linhas": 2, "cer_mediano": 0.65, "falhas": 1}
    assert out["nunca_parou"]["falhas"] == 1
    assert out["tentativas"] == {"1": 1, "2": 0, "3": 1, "nenhuma": 1}
    assert out["tentativas_sem_parar"] == 5
