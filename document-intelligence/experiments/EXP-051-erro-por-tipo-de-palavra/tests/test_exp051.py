"""EXP-051 — testes com dados fictícios: classe de palavra, repartição do erro por classe, mistura
trocada e H1–H4 nos limites. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-051-erro-por-tipo-de-palavra/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp051_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dec = _load("decompose")


def test_word_class():
    assert dec.word_class("casa") == "comum"
    assert dec.word_class("casa,") == "comum"
    assert dec.word_class("(livro)") == "comum"
    assert dec.word_class("de") == "curta"
    assert dec.word_class("a.") == "curta"
    assert dec.word_class("é") == "curta"
    assert dec.word_class("x=2") == "simbolo"
    assert dec.word_class("12") == "simbolo"
    assert dec.word_class("a/b") == "simbolo"
    assert dec.word_class("π") == "simbolo"
    assert dec.word_class("α,") == "simbolo"


def test_char_owner():
    assert dec.char_owner("de casa") == ["curta"] * 2 + ["espaco"] + ["comum"] * 4


def _total(parts):
    return sum(sum(v.values()) for v in parts.values())


def test_attribute_substitution_and_deletion():
    parts = dec.attribute("de casa", "do casa")
    assert parts["curta"]["sub"] == 1 and _total(parts) == 1
    parts = dec.attribute("de casa", "de csa")
    assert parts["comum"]["del"] == 1 and _total(parts) == 1


def test_attribute_insertions():
    # no meio de uma palavra: conta para ela
    parts = dec.attribute("de casa", "de caasa")
    assert parts["comum"]["ins"] == 1 and _total(parts) == 1
    # logo depois de uma palavra (antes do espaço): conta para a palavra da esquerda
    parts = dec.attribute("de casa", "dex casa")
    assert parts["curta"]["ins"] == 1 and _total(parts) == 1
    # no começo da linha: conta para a palavra da direita
    parts = dec.attribute("casa", "xcasa")
    assert parts["comum"]["ins"] == 1
    # espaço omitido conta para a classe espaço
    parts = dec.attribute("de casa", "decasa")
    assert parts["espaco"]["del"] == 1 and _total(parts) == 1


def test_attribute_sums_to_distance():
    for ref, hyp in [
        ("de 12 casas", "da 1Z casa"),
        ("o livro", ""),
        ("ab", "xyzw"),
        ("a b", "b a"),
    ]:
        assert _total(dec.attribute(ref, hyp)) == dec.distance(ref, hyp)


def test_summary_and_mix_swap():
    s = dec.summarize([("de casa", "do casa")])
    assert s["chars"] == 7 and s["errors"] == 1
    assert s["classes"]["curta"]["cer"] == 0.5
    assert s["classes"]["curta"]["ganho_se_perfeita"] == round(1 / 7, 4)
    author = {"classes": {"curta": {"cer": 0.8, "mix": 0.5}, "comum": {"cer": 0.4, "mix": 0.5}}}
    bressay = {"classes": {"curta": {"cer": 0.2, "mix": 0.1}, "comum": {"cer": 0.2, "mix": 0.9}}}
    assert dec.mix_swap(author, bressay) == round(0.1 * 0.8 + 0.9 * 0.4, 4)


def _sets(gain_short, gain_sym, author_cer, swapped, common_a, common_b):
    author = {
        "cer": author_cer,
        "classes": {
            "curta": {"ganho_se_perfeita": gain_short, "cer": 0.5, "mix": 0.5},
            "simbolo": {"ganho_se_perfeita": gain_sym, "cer": 0.5, "mix": 0.0},
            "comum": {"ganho_se_perfeita": 0.1, "cer": common_a, "mix": 0.5},
        },
    }
    bressay = {"classes": {"comum": {"cer": common_b}}}
    return author, bressay, swapped


def test_hypotheses_at_limits():
    a, b, sw = _sets(0.086, 0.049, 0.5775, 0.5775 - 0.086, 0.649, 0.40)
    h = dec.decide(a, b, sw)
    assert not (h["H1"] or h["H2"] or h["H3"] or h["H4"])
    assert h["decisao"] == dec.VERDICTS["nenhuma"]
    a, b, sw = _sets(0.087, 0.050, 0.5775, 0.5775 - 0.087, 0.650, 0.40)
    h = dec.decide(a, b, sw)
    assert h["H1"] and h["H2"] and h["H3"] and h["H4"]
    assert h["decisao"] == dec.VERDICTS["classe"]
    a, b, sw = _sets(0.0, 0.0, 0.5775, 0.5775, 0.650, 0.40)
    assert dec.decide(a, b, sw)["decisao"] == dec.VERDICTS["letra"]


def test_density_thirds():
    rows = [
        (8.0, 10, 5, 6, 4, 40, "a"),
        (9.0, 10, 3, 8, 1, 38, "b"),
        (12.0, 10, 2, 10, 0, 30, "c"),
        (13.0, 10, 2, 10, 0, 28, "d"),
        (16.0, 10, 1, 10, 0, 26, "e"),
        (18.0, 10, 1, 10, 1, 24, "f"),
    ]
    out = dec.density_thirds(rows)
    assert [t["linhas"] for t in out] == [2, 2, 2]
    assert out[0]["px_por_caractere"] == 8.5 and out[0]["cer"] == 0.4
    assert out[0]["razao_tamanho"] == 0.7 and out[2]["cer"] == 0.1
    assert out[0]["parte_do_erro"] == round(8 / 14, 4)
    assert out[0]["omissoes_no_erro"] == round(5 / 8, 4)
    assert out[0]["altura_caixa_mediana"] == 39 and out[0]["ids"] == ["a", "b"]
