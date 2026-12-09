"""EXP-057 — testes com dados fictícios: limpeza do corpus, modelo de língua de caracteres, guloso e
busca em feixe do CTC, H1–H3 nos limites. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-057-modelo-de-lingua-na-decodificacao/tests -q``"""

from __future__ import annotations

import importlib.util
import math
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp057_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


corpus = _load("corpus")
lm = _load("lm")
beam = _load("beam")
dec = _load("decide")


# --- corpus ---------------------------------------------------------------------------------------


def test_clean_text_nfc_spaces_and_short_lines():
    text = "Uma linha  bem   comprida de teste aqui\ncurta\n\n  Outra café com acento e espaço  "
    lines = corpus.clean_text(text)
    assert lines == ["Uma linha bem comprida de teste aqui", "Outra café com acento e espaço"]


def test_clean_text_drops_section_titles():
    assert corpus.clean_text("== Uma seção com título longo ==\nTexto normal com tamanho bom.") == [
        "Texto normal com tamanho bom."
    ]


def test_contaminated_only_with_long_needles():
    needles = corpus.needles(["frase inteira da medida aqui", "curta"])
    assert needles == ["frase inteira da medida aqui"]
    assert corpus.contaminated("antes frase inteira da medida aqui depois", needles)
    assert not corpus.contaminated("nada a ver com curta", needles)


# --- modelo de língua -----------------------------------------------------------------------------

ALPHABET = list("abc ")


def _sum_probs(model, context):
    return sum(math.exp(model.logprob(context, c)) for c in model.alphabet)


def test_lm_sums_to_one_seen_and_unseen_context():
    model = lm.CharLM(3, ALPHABET)
    model.fit(["abc abc abc", "cab cab"])
    for context in ("ab", "zz", "", "c "):
        assert abs(_sum_probs(model, context) - 1) < 1e-9


def test_lm_prefers_frequent_ngram():
    model = lm.CharLM(3, ALPHABET)
    model.fit(["abababab"])
    assert model.logprob("ab", "a") > model.logprob("ab", "c")


def test_lm_skips_characters_outside_alphabet():
    model = lm.CharLM(2, ALPHABET)
    model.fit(["abXab"])
    assert abs(_sum_probs(model, "b") - 1) < 1e-9
    assert "X" not in model.alphabet


def test_lm_unseen_is_uniform_floor():
    model = lm.CharLM(2, ALPHABET)
    assert abs(model.logprob("a", "b") - math.log(1 / 4)) < 1e-9


# --- guloso e feixe -------------------------------------------------------------------------------


def frame(blank, **chars):
    return (blank, [(" " if c == "_" else c, p) for c, p in chars.items()])


def test_greedy_collapses_repeats_and_blanks():
    frames = [frame(0.1, a=0.9), frame(0.1, a=0.9), frame(0.9, a=0.1), frame(0.2, a=0.8)]
    assert beam.greedy(frames) == "aa"


def test_beam_without_lm_matches_greedy_on_dominant_frames():
    frames = [frame(0.05, a=0.9, b=0.05), frame(0.9, a=0.1), frame(0.05, b=0.9, c=0.05)]
    assert beam.prefix_beam(frames, None, 0, 0, 8) == beam.greedy(frames) == "ab"


def test_beam_sums_paths_where_greedy_fails():
    frames = [frame(0.6, a=0.4), frame(0.6, a=0.4)]
    assert beam.greedy(frames) == ""
    assert beam.prefix_beam(frames, None, 0, 0, 8) == "a"


def test_beam_lm_breaks_near_tie():
    model = lm.CharLM(2, ALPHABET)
    model.fit(["bbbbbbbb"])
    frames = [frame(0.0, a=0.51, b=0.49)]
    assert beam.prefix_beam(frames, None, 0, 0, 8) == "a"
    assert beam.prefix_beam(frames, model, 1.0, 0, 8) == "b"


def test_beam_repeated_letter_needs_blank():
    frames = [frame(0.01, a=0.99), frame(0.98, a=0.02), frame(0.01, a=0.99)]
    assert beam.prefix_beam(frames, None, 0, 0, 8) == "aa"


# --- decisão --------------------------------------------------------------------------------------


def _runs(g, lm_):
    return {
        "G": {k: {"cer": v} for k, v in g.items()},
        "LM": {k: {"cer": v} for k, v in lm_.items()},
    }


def test_h1_h3_limits_and_decision():
    g = {"bressay": 0.232, "autor": 0.513, "gnhk": 0.145}
    ok = dec.decide(_runs(g, {"bressay": 0.217, "autor": 0.498, "gnhk": 0.155}))
    assert ok["H1"] and ok["H2"] and ok["H3"] and ok["decisao"] == "receita"
    near = dec.decide(_runs(g, {"bressay": 0.2171, "autor": 0.4981, "gnhk": 0.1551}))
    assert not near["H1"] and not near["H2"] and not near["H3"]
    assert near["decisao"] == "sem_ganho"
    pt_only = dec.decide(_runs(g, {"bressay": 0.20, "autor": 0.50, "gnhk": 0.17}))
    assert pt_only["decisao"] == "so_portugues"
