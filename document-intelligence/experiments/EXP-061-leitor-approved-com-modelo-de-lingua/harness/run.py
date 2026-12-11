"""EXP-061 — validação e teste do E1 (duas sementes) com o modelo de língua do site, sobre as
probabilidades de ``probs.py``. Ambiente do subprojeto (Python puro). Leituras só no D:; na saída,
só números.

Uso:
* ``python run.py validar``: grade α × β nas duas validações (a escolha usa só a do BRESSAY);
* ``python run.py testar``: E1g (guloso) e E1d (feixe) nos três conjuntos de teste.
"""

from __future__ import annotations

import importlib.util
import json
import statistics
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-061")
HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
SEEDS = ("s1234", "s4321")
ALPHAS, BETAS = (0.3, 0.5, 0.8), (1.0, 2.0, 3.0)
VAL_SETS = ("validacao", "validacao_gnhk")
CHOICE_SET = "validacao"
TEST_SETS = ("bressay", "gnhk", "autor")


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def choose(grid: dict, seeds=SEEDS, on: str = CHOICE_SET) -> dict:
    """``grid["<semente> a=<α> b=<β>"][on]`` = CER. Escolhe o α e o β de menor CER médio entre as
    sementes; empate fica com o menor α, depois o menor β. A semente para o produto é a de menor CER
    nesse ponto (empate: a primeira)."""
    points = {}
    for key, entry in grid.items():
        seed, rest = key.split(" ", 1)
        if seed in seeds:
            a, b = rest.removeprefix("a=").split(" b=")
            points.setdefault((float(a), float(b)), {})[seed] = entry[on]
    complete = {p: v for p, v in points.items() if len(v) == len(seeds)}
    mean = {p: round(statistics.fmean(v.values()), 4) for p, v in complete.items()}
    alpha, beta = min(mean, key=lambda p: (mean[p], *p))
    per_seed = complete[(alpha, beta)]
    best_seed = min(seeds, key=lambda s: (per_seed[s], seeds.index(s)))
    return {
        "alpha": alpha,
        "beta": beta,
        "cer": mean[(alpha, beta)],
        "borda": beta in (min(BETAS), max(BETAS)) or alpha in (min(ALPHAS), max(ALPHAS)),
        "semente_produto": best_seed,
    }


def _probs(seed: str, name: str) -> list[dict]:
    return json.loads((WORK / f"probs-{seed}" / f"{name}.json").read_text("utf-8"))


def _site():
    return _module(
        EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/run.py", "r059"
    )


def validate() -> None:
    r059 = _site()
    _, _, dec = r059.r057._support()
    characters = r059._characters()
    lms = r059._pair("D")
    path = WORK / "validacao.json"
    result = json.loads(path.read_text("utf-8")) if path.is_file() else {"grade": {}, "guloso": {}}
    for seed in SEEDS:
        rows = {s: _probs(seed, s) for s in VAL_SETS}
        if seed not in result["guloso"]:
            result["guloso"][seed] = {
                s: r059.r057._cer(r059.decode_rows(rows[s], characters, {}, 0, 0)[0], dec)
                for s in VAL_SETS
            }
        for alpha in ALPHAS:
            for beta in BETAS:
                key = f"{seed} a={alpha} b={beta}"
                if key in result["grade"]:
                    continue
                entry = {}
                for name in VAL_SETS:
                    reads, seconds = r059.decode_rows(rows[name], characters, lms, alpha, beta)
                    entry[name] = r059.r057._cer(reads, dec)
                    entry[f"s_media_{name}"] = round(statistics.fmean(seconds), 4)
                result["grade"][key] = entry
                path.write_text(json.dumps(result, indent=1), "utf-8")
                print(key, json.dumps(entry), flush=True)
    result["escolha"] = choose(result["grade"])
    path.write_text(json.dumps(result, indent=1), "utf-8")
    print("escolha", json.dumps(result["escolha"]), flush=True)


def test() -> None:
    r059 = _site()
    d052, dense, dec = r059.r057._support()
    characters = r059._characters()
    choice = json.loads((WORK / "validacao.json").read_text("utf-8"))["escolha"]
    lms = r059._pair("D")
    measures_path, reads_path = WORK / "teste-medidas.json", WORK / "teste.json"
    measures = json.loads(measures_path.read_text("utf-8")) if measures_path.is_file() else {}
    reads = json.loads(reads_path.read_text("utf-8")) if reads_path.is_file() else {}
    for seed in SEEDS:
        for cond, models in (("E1g", {}), ("E1d", lms)):
            key = f"{cond}-{seed}"
            measures.setdefault(key, {})
            reads.setdefault(key, {})
            for name in TEST_SETS:
                if name in measures[key]:
                    continue
                rows, seconds = r059.decode_rows(
                    _probs(seed, name), characters, models, choice["alpha"], choice["beta"]
                )
                result = r059.r057.measure(rows, seconds, d052, dense, dec)
                if models:
                    result["fracao_EN"] = round(
                        sum(r["modelo"] == "EN" for r in rows) / len(rows), 4
                    )
                measures[key][name] = result
                reads[key][name] = rows
                reads_path.write_text(json.dumps(reads, ensure_ascii=False), "utf-8")
                measures_path.write_text(json.dumps(measures, indent=1), "utf-8")
                print(key, name, json.dumps(result), flush=True)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    {"validar": validate, "testar": test}[args[0]]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
