"""EXP-054 — testes com dados fictícios: amostra, tamanho da imagem, limpeza da saída do VLM e
H1–H3 nos limites. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-054-vlm-local-nas-linhas/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp054_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sample = _load("sample")
vlm = _load("vlm_lines")
dec = _load("decide")


# --- amostra --------------------------------------------------------------------------------------


def test_sample_items_deterministic_in_order_without_repeats():
    items = [{"id": f"l{i:03d}"} for i in range(100)]
    a = sample.sample_items(items, 30, "exp-054")
    assert a == sample.sample_items(items, 30, "exp-054")
    ids = [i["id"] for i in a]
    assert len(ids) == 30 and len(set(ids)) == 30 and ids == sorted(ids)
    assert a != sample.sample_items(items, 30, "outra")


def test_sample_items_small_set_returns_all():
    items = [{"id": "a"}, {"id": "b"}]
    assert sample.sample_items(items, 5, "s") == items


# --- tamanho --------------------------------------------------------------------------------------


def test_scaled_size_height_96():
    assert vlm.scaled_size(200, 20) == (960, 96)
    assert vlm.scaled_size(100, 192) == (50, 96)


def test_scaled_size_limits_longest_side():
    w, h = vlm.scaled_size(1000, 20)  # 4.800 × 96 → 1.600 × 32
    assert (w, h) == (1600, 32)
    w, h = vlm.scaled_size(10, 200)  # 5 × 96 continua dentro do limite
    assert (w, h) == (5, 96)


# --- limpeza --------------------------------------------------------------------------------------


def test_clean_strips_wrappers_and_newlines():
    assert vlm.clean('"Livro de teste"') == "Livro de teste"
    assert vlm.clean("`Capítulo 1`") == "Capítulo 1"
    assert vlm.clean("“uma frase”") == "uma frase"
    assert vlm.clean("```\nLivro de\nteste\n```") == "Livro de teste"
    assert vlm.clean("```text\nLivro\n```") == "Livro"
    assert vlm.clean("Livro\nde  teste\n") == "Livro de teste"


def test_clean_keeps_plain_text():
    assert vlm.clean('Ele disse: "sim", e foi.') == 'Ele disse: "sim", e foi.'
    assert vlm.clean("ação já feita") == "ação já feita"
    assert vlm.clean("") == ""


# --- decisão --------------------------------------------------------------------------------------


def _runs(vlm_author, vlm_bressay=0.20, r1_author=0.5127, r1_bressay=0.20):
    return {
        "R1": {"autor": {"cer": r1_author}, "bressay": {"cer": r1_bressay}},
        "VLM": {"autor": {"cer": vlm_author}, "bressay": {"cer": vlm_bressay}},
    }


def test_h1_limit():
    assert not dec.decide(_runs(0.4137), 10.0, 3.0)["H1"]  # 9,9 pontos
    assert dec.decide(_runs(0.4127), 10.0, 3.0)["H1"]  # 10,0 pontos


def test_h2_tie_counts():
    assert dec.decide(_runs(0.3, vlm_bressay=0.20), 10.0, 3.0)["H2"]
    assert not dec.decide(_runs(0.3, vlm_bressay=0.2001), 10.0, 3.0)["H2"]


def test_h3_limits():
    assert dec.decide(_runs(0.3), 15.0, 5.0)["H3"]
    assert not dec.decide(_runs(0.3), 15.01, 5.0)["H3"]
    assert not dec.decide(_runs(0.3), 15.0, 5.01)["H3"]


def test_decision():
    assert dec.decide(_runs(0.30), 10.0, 3.0)["decisao"] == "professor"
    assert dec.decide(_runs(0.30), 20.0, 3.0)["decisao"] == "professor_caro"
    assert dec.decide(_runs(0.45), 10.0, 3.0)["decisao"] == "sem_professor"
