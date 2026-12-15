"""EXP-065 — validação (α × β × poda na val 500) e teste de D* e K*, com o B1 (duas sementes) e
a escolha por linha entre o português e o ENPD, feixe 8. Ambiente do subprojeto (Python puro).
Leituras só no D:; na saída, só números.

Uso: ``python decodificar.py validar`` e depois ``python decodificar.py testar``.
"""

from __future__ import annotations

import json
import statistics
import sys

from comum import (
    CONDITIONS,
    MEMORY_LIMIT_MB,
    SEEDS,
    TEST_SETS,
    WORK,
    WORK064,
    r059,
    read_json,
    write_json,
)
from construir import _load, lm_path

ALPHAS, BETAS = (0.1, 0.2, 0.3, 0.5), (1.0, 2.0, 3.0)
CHOICE_SET = "validacao"
PRUNE_TOLERANCE = 0.003


def key(cond: str, k: int, seed: str, alpha: float, beta: float) -> str:
    return f"{cond} k={k} {seed} a={alpha} b={beta}"


def fitting_k(memory: dict, cond: str, ks=(1, 2, 3), limit: float = MEMORY_LIMIT_MB) -> int | None:
    """A menor poda cuja memória (português + ENPD) cabe no limite."""
    ok = [k for k in ks if memory[f"{cond} k={k}"]["mb_a_mais"] <= limit]
    return min(ok) if ok else None


def best_point(grid: dict, cond: str, k: int, seeds=SEEDS, alphas=ALPHAS, betas=BETAS) -> dict:
    """Menor CER médio das sementes; empate: menor α, depois menor β."""
    points = []
    for alpha in alphas:
        for beta in betas:
            cers = [grid[key(cond, k, s, alpha, beta)] for s in seeds]
            points.append((round(statistics.fmean(cers), 4), alpha, beta, cers))
    cer, alpha, beta, cers = min(points, key=lambda p: (p[0], p[1], p[2]))
    return {
        "k": k,
        "alpha": alpha,
        "beta": beta,
        "cer": cer,
        "borda": alpha in (alphas[0], alphas[-1]) or beta in (betas[0], betas[-1]),
        "semente_produto": seeds[min(range(len(seeds)), key=lambda i: cers[i])],
    }


def choose_condition(grid: dict, cond: str, memory: dict) -> dict:
    """O ponto da condição com a poda que cabe; inválida se não couber ou se a poda perder mais
    que a tolerância contra o sem poda."""
    k = fitting_k(memory, cond)
    full = best_point(grid, cond, 1)
    if k is None:
        return {**full, "valida": False, "motivo": "memoria"}
    point = best_point(grid, cond, k)
    ok = round(point["cer"] - full["cer"], 4) <= PRUNE_TOLERANCE
    return {**point, "cer_sem_poda": full["cer"], "valida": ok, "motivo": None if ok else "poda"}


def choose_k_star(choices: dict) -> str | None:
    valid = [c for c in ("K1", "K2") if choices[c]["valida"]]
    return min(valid, key=lambda c: (choices[c]["cer"], c)) if valid else None


def _rows(seed: str, name: str) -> list[dict]:
    base = WORK if name == "dev" else WORK064
    return read_json(base / f"probs-{seed}" / f"{name}.json")


def _models(cond: str, k: int) -> dict:
    return {"PT": _load(lm_path(cond, k)), "EN": _load(lm_path("EN", k))}


def validate() -> None:
    run = r059()
    _, _, dec = run.r057._support()
    characters = run._characters()
    memory = read_json(WORK / "memoria.json")
    path = WORK / "validacao.json"
    result = read_json(path) if path.is_file() else {"grade": {}}
    rows = {s: _rows(s, CHOICE_SET) for s in SEEDS}
    for cond in CONDITIONS:
        for k in sorted({1, fitting_k(memory, cond) or 1}):
            models = None
            for seed in SEEDS:
                for alpha in ALPHAS:
                    for beta in BETAS:
                        name = key(cond, k, seed, alpha, beta)
                        if name in result["grade"]:
                            continue
                        models = models or _models(cond, k)
                        reads, _ = run.decode_rows(rows[seed], characters, models, alpha, beta)
                        result["grade"][name] = run.r057._cer(reads, dec)
                        write_json(path, result)
                        print(name, result["grade"][name], flush=True)
            del models
    choices = {c: choose_condition(result["grade"], c, memory) for c in CONDITIONS}
    result["escolha"] = choices
    result["K*"] = choose_k_star(choices)
    write_json(path, result)
    print(json.dumps({"escolha": choices, "K*": result["K*"]}), flush=True)


def test() -> None:
    run = r059()
    d052, dense, dec = run.r057._support()
    characters = run._characters()
    validation = read_json(WORK / "validacao.json")
    measures_path, reads_path = WORK / "teste-medidas.json", WORK / "leituras.json"
    measures = read_json(measures_path) if measures_path.is_file() else {}
    reads = read_json(reads_path) if reads_path.is_file() else {}
    plan = [("D*", "D", validation["escolha"]["D"])]
    if validation["K*"]:
        star = validation["K*"]
        plan.append(("K*", star, validation["escolha"][star]))

    def run_one(label: str, name: str, rows, models, alpha, beta) -> None:
        measures.setdefault(label, {})
        reads.setdefault(label, {})
        if name in measures[label]:
            return
        out, seconds = run.decode_rows(rows, characters, models, alpha, beta)
        result = run.r057.measure(out, seconds, d052, dense, dec)
        if models:
            result["fracao_EN"] = round(sum(r["modelo"] == "EN" for r in out) / len(out), 4)
        measures[label][name] = result
        reads[label][name] = out
        write_json(reads_path, reads, indent=None)
        write_json(measures_path, measures)
        print(label, name, json.dumps(result), flush=True)

    for seed in SEEDS:
        run_one(f"{seed}/g", "dev", _rows(seed, "dev"), {}, 0, 0)
    for label, cond, choice in plan:
        models = _models(cond, choice["k"])
        for seed in SEEDS:
            names = (*TEST_SETS, "dev") if label == "D*" else TEST_SETS
            for name in names:
                rows = _rows(seed, name)
                run_one(f"{seed}/{label}", name, rows, models, choice["alpha"], choice["beta"])
        del models


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    {"validar": validate, "testar": test}[args[0]]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
