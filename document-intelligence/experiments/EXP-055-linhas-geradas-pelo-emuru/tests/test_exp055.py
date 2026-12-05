"""EXP-055 — testes com dados fictícios: frases, estilos, degradação, portões do piloto e H1–H3
nos limites. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-055-linhas-geradas-pelo-emuru/tests -q``"""

from __future__ import annotations

import importlib.util
import random
from pathlib import Path

from PIL import Image, ImageDraw

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp055_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


texts = _load("texts")
styles = _load("styles")
render = _load("render")
dec = _load("decide")

CORPUS = " ".join(
    "o livro de teste tem um capítulo primeiro com frases simples e uma ação já feita".split() * 20
)
CHARSET = set("abcdefghijklmnopqrstuvwxyzáãçéêíóõú ")


# --- frases ---------------------------------------------------------------------------------------


def test_sentences_deterministic_and_bounded():
    a = texts.sentences(CORPUS + " Ωmega", 50, "s", CHARSET)
    b = texts.sentences(CORPUS + " Ωmega", 50, "s", CHARSET)
    assert a == b and len(a) == 50
    for s in a:
        assert 3 <= len(s.split()) <= 10
        assert all(c in CHARSET for c in s)
    assert texts.sentences(CORPUS, 50, "outra", CHARSET) != a


# --- estilos --------------------------------------------------------------------------------------


def _row(item, photo, width, height=64, text="linha de teste"):
    return {"item_id": item, "writer": photo, "text": text, "width": width, "height": height}


def test_pick_styles_one_per_photo_and_width_limit():
    rows = [
        _row("a1", "fotoA", 500),
        _row("a2", "fotoA", 600),
        _row("b1", "fotoB", 800),  # passa de 768
        _row("b2", "fotoB", 300, text="  "),  # texto vazio
        _row("c1", "fotoC", 1536, height=128),  # 768 depois de ir a 64 px: passa
        _row("d1", "fotoD", 1538, height=128),  # 769: fora
    ]
    picked = styles.pick_styles(rows, "s")
    assert [p["writer"] for p in picked] == ["fotoA", "fotoC"]
    assert picked[0]["item_id"] in {"a1", "a2"}
    assert styles.pick_styles(rows, "s") == picked


# --- degradação -----------------------------------------------------------------------------------


def _line(width):
    image = Image.new("L", (width, 64), 255)
    ImageDraw.Draw(image).line([(5, 40), (width - 5, 30)], fill=0, width=3)
    return image


def test_degrade_same_seed_same_image():
    p = render.degrade_params(random.Random("exp-055-x"))
    a = render.degrade(_line(300), p, "exp-055-x")
    b = render.degrade(_line(300), render.degrade_params(random.Random("exp-055-x")), "exp-055-x")
    assert a.tobytes() == b.tobytes() and a.mode == "L"


def test_degrade_params_do_not_depend_on_image():
    rng1, rng2 = random.Random("exp-055-7"), random.Random("exp-055-7")
    p1, p2 = render.degrade_params(rng1), render.degrade_params(rng2)
    assert p1 == p2
    # duas imagens de tamanhos diferentes recebem os mesmos sorteios e saem degradadas
    small, big = render.degrade(_line(200), p1, "n"), render.degrade(_line(700), p2, "n")
    assert small.size != big.size


def test_font_line_draws_ink():
    font = sorted(render.FONTS.glob("*.ttf"))[0]
    image = render.font_line("um teste", font, random.Random("f"))
    assert image.mode == "L" and image.getextrema()[0] < 128


# --- portões do piloto ----------------------------------------------------------------------------


def test_gates_limits():
    g = dec.gates(peak_gb=5.0, median_s=18.0, cer_c0=0.50, fail_rate=0.20)
    assert g["P1"] and g["P2"] and g["P3"] and g["N"] == 6000  # 18 s x 6000 = 30 h exatas
    g = dec.gates(peak_gb=5.01, median_s=18.0, cer_c0=0.50, fail_rate=0.20)
    assert not g["P1"] and g["N"] is None
    g = dec.gates(peak_gb=4.0, median_s=18.1, cer_c0=0.30, fail_rate=0.0)
    assert g["P2"] and g["N"] == 3000
    g = dec.gates(peak_gb=4.0, median_s=36.1, cer_c0=0.30, fail_rate=0.0)
    assert not g["P2"] and g["N"] is None
    g = dec.gates(peak_gb=4.0, median_s=5.0, cer_c0=0.501, fail_rate=0.0)
    assert not g["P3"] and g["N"] is None
    g = dec.gates(peak_gb=4.0, median_s=5.0, cer_c0=0.30, fail_rate=0.201)
    assert not g["P3"] and g["N"] is None


# --- decisão --------------------------------------------------------------------------------------


def _runs(e1, f1, gnhk=0.150, accents=0.50):
    return {
        "E1": {"bressay": e1, "gnhk": gnhk, "acentos": accents},
        "F1": {"bressay": f1, "gnhk": 0.150, "acentos": 0.55},
    }


def test_decide_limits_and_outcomes():
    d = dec.decide(_runs(0.250, 0.270, gnhk=0.151, accents=0.50))
    assert d["H1"] and d["H2"] and d["H3"] and d["decisao"] == "fonte"
    d = dec.decide(_runs(0.270, 0.2899))
    assert not d["H1"] and d["H2"] and d["decisao"] == "sintetico"
    d = dec.decide(_runs(0.2701, 0.300))
    assert d["H1"] and not d["H2"] and d["decisao"] == "fecha"
    d = dec.decide(_runs(0.240, 0.300, gnhk=0.1511, accents=0.5001))
    assert not d["H2"] and not d["H3"]


def test_decide_seed_rule():
    assert not dec.decide(_runs(0.200, 0.250, gnhk=0.130))["repetir"]
    assert dec.decide(_runs(0.200, 0.2299, gnhk=0.130))["repetir"]  # H1 a 0,99 ponto
    assert dec.decide(_runs(0.2601, 0.300, gnhk=0.130))["repetir"]  # H2 a 0,99 ponto
    assert dec.decide(_runs(0.200, 0.250, gnhk=0.1450))["repetir"]  # GNHK a 0,1 ponto
