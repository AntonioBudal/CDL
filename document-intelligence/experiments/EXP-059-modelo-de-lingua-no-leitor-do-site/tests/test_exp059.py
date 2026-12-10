"""EXP-059 — testes com dados fictícios: cópia do preparo do motor, filtro de domínio público,
poda do modelo de língua, escolha da poda e H1–H3 nos limites. Rodar a partir de
``document-intelligence/``:
``uv run pytest experiments/EXP-059-modelo-de-lingua-no-leitor-do-site/tests -q``"""

from __future__ import annotations

import ast
import importlib.util
import math
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1] / "harness"
EXP057 = Path(__file__).resolve().parents[2] / "EXP-057-modelo-de-lingua-na-decodificacao/harness"
MOTOR = Path("C:/Users/User/caderno/caderno-leitura-0.1/motor/leitorum_motor/pipeline.py")


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


lm = _load(EXP057 / "lm.py", "t059_lm")
corpus_pd = _load(HERE / "corpus_pd.py", "t059_corpus_pd")
tools = _load(HERE / "lmtools.py", "t059_lmtools")
dec = _load(HERE / "decide.py", "t059_decide")
sets = _load(HERE / "sets.py", "t059_sets")


# --- cópia do motor -------------------------------------------------------------------------------


def _functions(path: Path) -> dict[str, str]:
    tree = ast.parse(path.read_text("utf-8"))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            out[node.name] = ast.dump(node)
    return out


@pytest.mark.skipif(not MOTOR.is_file(), reason="motor do Leitorum ausente")
def test_site_reader_is_an_exact_copy_of_the_motor():
    mine, theirs = _functions(HERE / "site_reader.py"), _functions(MOTOR)
    for name in ("rec_input", "ctc_greedy", "prepare_line"):
        assert mine[name] == theirs[name], name


# --- domínio público ------------------------------------------------------------------------------


def test_is_public_domain():
    yes = [
        "Template:PD-old",
        "Predefinição:DP-2",
        "Category:Public domain works",
        "Template:PD/1923",
    ]
    no = [
        "Template:CC-BY-SA-4.0",
        "Template:Not-PD-US-expired-min-year",
        "Template:PDF",
        "Category:X",
    ]
    for name in yes:
        assert corpus_pd.is_public_domain([name]), name
    for name in no:
        assert not corpus_pd.is_public_domain([name]), name
    assert not corpus_pd.is_public_domain([])


def test_parent_title():
    assert corpus_pd.parent("Obra/Capítulo 1") == "Obra"
    assert corpus_pd.parent("Obra") is None


# --- validação em inglês --------------------------------------------------------------------------


def test_held_out_lines_and_photos():
    rows = [
        {"item_id": "gnhk:a-l001", "native_id": "a-l001"},
        {"item_id": "gnhk:a-l002", "native_id": "a-l002"},
        {"item_id": "gnhk:b-l001", "native_id": "b-l001"},
    ]
    used = ["gnhk:a-l001", "ufpr-bfl:x"]
    assert [r["item_id"] for r in sets.held_out_lines(rows, used)] == ["gnhk:a-l002", "gnhk:b-l001"]
    assert [r["item_id"] for r in sets.held_out_photos(rows, used)] == ["gnhk:b-l001"]


# --- poda -----------------------------------------------------------------------------------------

ALPHABET = list("abc ")


def _model():
    model = lm.CharLM(3, ALPHABET)
    model.fit(["abc abc abc abc", "cab", "bca bca"])
    return model


@pytest.mark.parametrize("k", [1, 2, 3, 5])
def test_pruned_model_still_sums_to_one(k):
    pruned = tools.prune(_model(), k)
    for context in ("", "ab", "ca", "zz", "\x02\x02"):
        total = sum(math.exp(pruned.logprob(context, c)) for c in pruned.alphabet)
        assert math.isclose(total, 1.0, rel_tol=1e-9), (k, context)


def test_prune_drops_rare_ngrams_and_keeps_unigrams():
    model = _model()
    pruned = tools.prune(model, 2)
    assert all(c >= 2 for key, c in pruned.counts.items() if len(key) > 1)
    assert {k for k in model.counts if len(k) == 1} <= set(pruned.counts)
    assert len(pruned.counts) < len(model.counts)
    assert tools.prune(model, 1).counts == model.counts


# --- escolha da poda ------------------------------------------------------------------------------


def test_choose_k_largest_within_tolerance():
    assert tools.choose_k({1: 0.200, 2: 0.202, 3: 0.203, 5: 0.2031}) == 3
    assert tools.choose_k({1: 0.200, 2: 0.2031, 3: 0.21, 5: 0.22}) == 1
    assert tools.choose_k({1: 0.200, 2: 0.199, 3: 0.200, 5: 0.200}) == 5


# --- decisão --------------------------------------------------------------------------------------


def _runs(g0, dp):
    def cond(values):
        return {k: {"cer": v} for k, v in zip(("bressay", "gnhk", "autor"), values, strict=True)}

    return {"G0": cond(g0), "Dp": cond(dp)}


def test_decide_at_the_limits_goes_to_site():
    runs = _runs(g0=(0.299, 0.151, 0.589), dp=(0.269, 0.151, 0.600))
    out = dec.decide(runs, {"mb": 300.0, "s_pagina": 2.0})
    assert (out["H1"], out["H2"], out["H3"], out["decisao"]) == (True, True, True, "ao_site")


def test_decide_outcomes():
    cheap = {"mb": 100.0, "s_pagina": 1.0}
    heavy = {"mb": 301.0, "s_pagina": 1.0}
    assert (
        dec.decide(_runs((0.299, 0.151, 0.5), (0.2691, 0.14, 0.5)), cheap)["decisao"] == "sem_ganho"
    )
    assert dec.decide(_runs((0.299, 0.151, 0.5), (0.25, 0.14, 0.5)), heavy)["decisao"] == (
        "formato_compacto"
    )
    assert dec.decide(_runs((0.299, 0.151, 0.5), (0.25, 0.1511, 0.5)), cheap)["decisao"] == (
        "ingles_piora"
    )
