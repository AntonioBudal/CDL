"""EXP-060 — testes com dados fictícios: seleção das páginas novas, escolha do candidato pelo
orçamento de memória e H1–H3 nos limites. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-060-mais-portugues-em-dominio-publico/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "harness"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


corpus = _load(HERE / "corpus_pt.py", "t060_corpus")


def _stats():
    keys = ("sorteadas", "repetidas", "sem_texto", "pd_na_pagina", "pd_na_obra", "sem_pd")
    return dict.fromkeys(keys, 0)


def test_select_keeps_only_new_public_domain_pages_with_text():
    pages = [
        {"title": "Livro de Teste", "clean": "texto", "categories": ["Predefinição:DP-2"]},
        {"title": "Já no L1", "clean": "texto", "categories": ["Predefinição:DP-1"]},
        {"title": "Sem texto", "clean": "", "categories": ["Predefinição:DP-1"]},
        {"title": "Obra/Capítulo 1", "clean": "abc", "categories": []},
        {"title": "Livre não DP", "clean": "abc", "categories": ["Template:CC-BY-SA-4.0"]},
        {"title": "Livro de Teste", "clean": "texto", "categories": ["Predefinição:DP-2"]},
    ]
    skip = {"Já no L1"}
    stats = _stats()
    records = corpus.select(pages, skip, {"Obra": ["Predefinição:DP-3"]}, stats)
    assert [r["title"] for r in records] == ["Livro de Teste", "Obra/Capítulo 1"]
    assert [r["onde"] for r in records] == ["pd_na_pagina", "pd_na_obra"]
    assert records[0]["chars"] == 5 and len(records[0]["sha256"]) == 64
    assert stats == {
        "sorteadas": 4,
        "repetidas": 2,
        "sem_texto": 1,
        "pd_na_pagina": 1,
        "pd_na_obra": 1,
        "sem_pd": 1,
    }
    assert "Livre não DP" in skip


run = _load(HERE / "run.py", "t060_run")
dec = _load(HERE / "decide.py", "t060_decide")


def test_choose_candidate_respects_budget_and_breaks_ties_by_memory():
    configs = {
        "Dp": {"cer": 0.1687, "mb": 289.0},
        "D2-k1": {"cer": 0.1600, "mb": 410.0},
        "D2-k2": {"cer": 0.1650, "mb": 220.0},
        "D2-k3": {"cer": 0.1654, "mb": 170.0},
    }
    assert run.choose_candidate(configs) == "D2-k3"  # dentro de 0,05 ponto do D2-k2, mais barato
    configs["D2-k3"]["cer"] = 0.1656
    assert run.choose_candidate(configs) == "D2-k2"
    assert run.choose_candidate({"D2-k1": {"cer": 0.1, "mb": 300.1}}) is None
    assert run.choose_candidate({"Dp": {"cer": 0.2, "mb": 300.0}}) == "Dp"


def test_best_point_tie_keeps_smallest_alpha_then_beta():
    grid = {
        "Dp a=0.5 b=3.0": {"cer": 0.17},
        "Dp a=0.3 b=4.0": {"cer": 0.17},
        "Dp a=0.3 b=5.0": {"cer": 0.18},
        "D2-k1 a=0.3 b=2.0": {"cer": 0.10},
    }
    point = run.best_point(grid, "Dp")
    assert (point["alpha"], point["beta"], point["borda"]) == (0.3, 4.0, False)


def _runs(dp, c):
    def cond(values):
        return {k: {"cer": v} for k, v in zip(("bressay", "gnhk", "autor"), values, strict=True)}

    return {"Dp": cond(dp), "C": cond(c)}


def test_decide_at_the_limits():
    cost = {"mb": 300.0, "s_carga": 3.0, "s_carga_dp": 2.0, "s_pagina": 2.0}
    out = dec.decide(_runs((0.211, 0.125, 0.53), (0.206, 0.127, 0.55)), cost)
    assert (out["H1"], out["H2"], out["H3"], out["decisao"]) == (True, True, True, "trocar_modelos")


def test_decide_failures():
    ok = {"mb": 200.0, "s_carga": 2.0, "s_carga_dp": 2.0, "s_pagina": 1.0}
    assert dec.decide(_runs((0.211, 0.125, 0.5), (0.2061, 0.12, 0.5)), ok)["H1"] is False
    assert dec.decide(_runs((0.211, 0.125, 0.5), (0.20, 0.1271, 0.5)), ok)["H2"] is False
    slow = {**ok, "s_carga": 3.01}
    assert (
        dec.decide(_runs((0.211, 0.125, 0.5), (0.20, 0.12, 0.5)), slow)["decisao"] == "motor_fica"
    )
    assert dec.decide({"Dp": {}}, {})["decisao"] == "motor_fica"
