"""EXP-065 — testes com dados fictícios."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))

import analisar  # noqa: E402
import conjuntos  # noqa: E402
import construir  # noqa: E402
import decide  # noqa: E402
import decodificar  # noqa: E402


def _dist(a: str, b: str) -> int:
    return sum(analisar.ops(a, b).values())


def test_dev_exclui_congeladas_e_para_em_pagina_de_treino():
    official = [{"id": f"0001-001-01-0{i}"} for i in range(1, 5)] + [{"id": "0002-001-01-01"}]
    dev = conjuntos.dev_lines(official, {"0001-001-01-01", "0001-001-01-02"}, {"0009-001"})
    assert [x["id"] for x in dev] == ["0001-001-01-03", "0001-001-01-04", "0002-001-01-01"]
    with pytest.raises(conjuntos.DevClashError):
        conjuntos.dev_lines(official, set(), {"0002-001"})
    with pytest.raises(ValueError):
        conjuntos.dev_lines(official, {"9999-001-01-01"}, set())


def test_contaminacao_tira_linha_que_contem_linha_de_medida():
    def contaminated(text, needles):
        return any(n in text for n in needles)

    lines = ["Livro de Teste no capítulo um", "outra linha  qualquer", "nada a ver"]
    kept, removed = construir.filter_lines(lines, ["linha qualquer"], contaminated)
    assert kept == ["Livro de Teste no capítulo um", "nada a ver"]
    assert removed == 1
    assert construir.mix(["a"], ["b", "c"], 3) == ["a", "b", "c", "b", "c", "b", "c"]


def test_copias_proximas():
    train = ["o livro de teste tem um capitulo", "linha sem relacao alguma aqui"]
    tests = ["o livro de teste tem um capítulo", "texto novo sem nada parecido"]
    assert construir.near_copies(tests, train, _dist) == 1


def test_operacoes_e_tetos():
    assert analisar.ops("casa", "cas") == {"omissoes": 1, "trocas": 0, "insercoes": 0}
    assert analisar.ops("casa", "caza") == {"omissoes": 0, "trocas": 1, "insercoes": 0}
    assert analisar.ops("casa", "casas") == {"omissoes": 0, "trocas": 0, "insercoes": 1}
    pairs = [("Ação, já", "acao ja")]
    out = analisar.ceilings(pairs, _dist)
    assert out["cer"] == round(5 / 8, 4)
    assert out["sem_maiusculas"] == round(4 / 8, 4)
    assert out["sem_acentos"] == round(2 / 8, 4)
    assert out["sem_pontuacao"] == round(4 / 8, 4)
    assert analisar.no_spaces("a b") == "ab"


def test_reparticao_por_pessoa_e_linhas_perdidas():
    pairs = [
        ("0001-001-01-01", "abcd", "abcd"),
        ("0001-001-01-02", "abcd", ""),
        ("0002-001-01-01", "abcd", "abce"),
    ]
    out = analisar.breakdown(pairs, _dist, set("abcd"))
    lost = {"linhas": 1, "fracao_das_linhas": 0.3333, "fracao_do_erro": 0.8}
    assert out["linhas_perdidas"] == lost
    assert out["pessoas"]["paginas"] == 2
    assert out["pessoas"]["cer_pior"] == 0.5
    assert out["fora_do_alfabeto"]["caracteres"] == 0


def _grid(values: dict) -> dict:
    grid = {}
    for cond, k, alpha, beta, cers in values:
        for seed, cer in zip(decodificar.SEEDS, cers, strict=True):
            grid[decodificar.key(cond, k, seed, alpha, beta)] = cer
    return grid


def _full(cond: str, k: int, base: float) -> list:
    return [
        (cond, k, a, b, [base + 0.01, base + 0.01])
        for a in decodificar.ALPHAS
        for b in decodificar.BETAS
    ]


def test_escolha_com_poda_e_memoria():
    memory = {f"K1 k={k}": {"mb_a_mais": mb} for k, mb in ((1, 350), (2, 180), (3, 140))}
    assert decodificar.fitting_k(memory, "K1") == 2
    values = _full("K1", 1, 0.08) + _full("K1", 2, 0.082)
    grid = _grid(values)
    grid[decodificar.key("K1", 2, "B1", 0.2, 2.0)] = 0.08
    grid[decodificar.key("K1", 2, "B1-s4321", 0.2, 2.0)] = 0.082
    choice = decodificar.choose_condition(grid, "K1", memory)
    assert (choice["k"], choice["alpha"], choice["beta"], choice["cer"]) == (2, 0.2, 2.0, 0.081)
    assert choice["valida"] and choice["semente_produto"] == "B1" and not choice["borda"]
    memory["K1 k=3"]["mb_a_mais"] = memory["K1 k=2"]["mb_a_mais"] = 400
    assert decodificar.choose_condition(grid, "K1", memory)["valida"] is False
    choices = {"K1": {"valida": True, "cer": 0.08}, "K2": {"valida": True, "cer": 0.079}}
    assert decodificar.choose_k_star(choices) == "K2"
    assert decodificar.choose_k_star({"K1": {"valida": False}, "K2": {"valida": False}}) is None


def _measures(d: dict, k: dict, k_seed2_bressay: float | None = None, s: float = 0.04) -> dict:
    out = {}
    for seed in ("B1", "B1-s4321"):
        out[f"{seed}/D*"] = {n: {"cer": v, "s_media": s} for n, v in d.items()}
        out[f"{seed}/K*"] = {n: {"cer": v, "s_media": s} for n, v in k.items()}
    if k_seed2_bressay is not None:
        out["B1-s4321/K*"]["bressay"]["cer"] = k_seed2_bressay
        out["B1/K*"]["bressay"]["cer"] = 2 * k["bressay"] - k_seed2_bressay
    return out


def test_hipoteses_nos_limites():
    d = {"bressay": 0.092, "gnhk": 0.123, "autor": 0.387, "ldod": 0.315}
    k = {"bressay": 0.082, "gnhk": 0.126, "autor": 0.392, "ldod": 0.320}
    h = decide.hypotheses(_measures(d, k), 250.0)
    assert h["H1"] and h["H2"] and h["H3"] and h["H4"]
    h = decide.hypotheses(_measures(d, {**k, "gnhk": 0.1261}), 250.0)
    assert not h["H2"]
    h = decide.hypotheses(_measures(d, k, k_seed2_bressay=0.0825), 250.0)
    assert h["H1"] and not h["H3"]
    assert not decide.hypotheses(_measures(d, k), 301.0)["H4"]
    assert not decide.hypotheses(_measures(d, k, s=0.07), 250.0)["H4"]
    assert decide.hypotheses({}, None)["sem_K"]


def test_saida_sem_texto():
    assert decide.only_numbers({"a": 1, "D k=1": {"mb": 2}, "K*": "K1", "x": [0.1, None]}) == []
    assert decide.only_numbers({"ref": "Livro de Teste capítulo um"}) == ["/ref"]
