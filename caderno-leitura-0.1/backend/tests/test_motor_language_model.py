"""Feature 124: modelo de língua do motor (``motor/leitorum_motor/lm.py``), só com dados fictícios.

O módulo é Python puro e é carregado pelo caminho, sem o ambiente do motor. A leitura com o motor real fica em
``test_digitize_motor_smoke.py``.
"""

import gzip
import importlib.util
import math
from pathlib import Path

import pytest

LM_PATH = Path(__file__).resolve().parents[2] / "motor" / "leitorum_motor" / "lm.py"
_spec = importlib.util.spec_from_file_location("motor_lm_124", LM_PATH)
lm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lm)

ALPHABET = list("abc ")


def counts_of(texts, order=3):
    """Contagens como o ``CharLM.fit`` do EXP-057: todas as ordens, com o início de texto marcado."""
    pad = lm.BOS * (order - 1)
    counts = {}
    for text in texts:
        padded = pad + text
        for i in range(len(pad), len(padded)):
            for k in range(order):
                key = padded[i - k : i] + padded[i]
                counts[key] = counts.get(key, 0) + 1
    return counts


def model(texts=("abc abc", "cab", "bca bca"), order=3):
    return lm.CharLM(order, len(ALPHABET), counts_of(texts, order))


def test_probabilities_sum_to_one():
    m = model()
    for context in ("", "ab", "ca", "zz", lm.BOS * 2):
        total = sum(math.exp(m.logprob(context, c)) for c in ALPHABET)
        assert math.isclose(total, 1.0, rel_tol=1e-9), context


def test_unknown_letter_gets_the_floor_not_zero():
    m = model()
    value = m.logprob("ab", "z")
    assert math.isfinite(value)
    assert value < m.logprob("ab", "c")


def test_dump_and_load_round_trip(tmp_path):
    m = model()
    path = tmp_path / "pt.lm.gz"
    lm.dump(path, 3, len(ALPHABET), m.counts)
    loaded = lm.load(path, len(ALPHABET))
    assert loaded.counts == m.counts
    assert loaded.stats == m.stats
    assert loaded.logprob("ab", "c") == m.logprob("ab", "c")


def test_load_rejects_other_alphabet_and_bad_files(tmp_path):
    path = tmp_path / "pt.lm.gz"
    lm.dump(path, 3, len(ALPHABET), model().counts)
    with pytest.raises(lm.FormatError):
        lm.load(path, len(ALPHABET) + 1)
    bad_header = tmp_path / "cabecalho.lm.gz"
    with gzip.open(bad_header, "wt", encoding="utf-8") as handle:
        handle.write("outro-formato/9\torder=3\talphabet=4\nab\t1\n")
    with pytest.raises(lm.FormatError):
        lm.load(bad_header, len(ALPHABET))
    not_gzip = tmp_path / "texto.lm.gz"
    not_gzip.write_text("não é gzip", encoding="utf-8")
    with pytest.raises(lm.FormatError):
        lm.load(not_gzip, len(ALPHABET))


def test_dump_rejects_tab_in_ngram(tmp_path):
    with pytest.raises(lm.FormatError):
        lm.dump(tmp_path / "x.lm.gz", 3, 4, {"a\tb": 1})


def frames_for(text, other="b"):
    """Uma coluna por letra, cada uma com a letra certa provável e outra possível, separadas por brancos."""
    frames = []
    for char in text:
        frames.append((0.05, [(char, 0.8), (other if char != other else "c", 0.15)]))
        frames.append((0.95, [(char, 0.04)]))
    return frames


def test_beam_without_language_model_reads_the_clear_text():
    text, score = lm.prefix_beam_scored(frames_for("abc"), None, 0.0, 0.0, 8)
    assert text == "abc"
    assert math.isfinite(score)


def test_select_prefers_the_model_that_knows_the_text():
    frames = [(0.05, [("a", 0.5), ("c", 0.45)]), (0.95, [("a", 0.04)])]
    knows_c = lm.CharLM(3, len(ALPHABET), counts_of(["ccc ccc ccc"]))
    knows_a = lm.CharLM(3, len(ALPHABET), counts_of(["aaa aaa aaa"]))
    text, key = lm.select(frames, {"PT": knows_c, "EN": knows_a}, 1.0, 0.0, 8)
    assert (text, key) == ("a", "EN")


def test_select_tie_keeps_the_first():
    same = model()
    text, key = lm.select(frames_for("ab"), {"PT": same, "EN": same}, 0.5, 3.0, 8)
    assert key == "PT"
    assert text == lm.prefix_beam_scored(frames_for("ab"), same, 0.5, 3.0, 8)[0]


def test_alphabet_size_ignores_blank_and_repeats():
    assert lm.alphabet_size(["blank", "a", "b", "a", " "]) == 3
