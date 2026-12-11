"""EXP-060 — PTPD2 (PTPD + páginas novas em domínio público), podas, memória e carga, validação e
teste, sobre as probabilidades do leitor do site do EXP-059. Ambiente do subprojeto (Python puro).
Leituras só no D:; na saída, só números.

Uso:
* ``python run.py construir``: PTPD2 e as podas k ∈ {2, 3}; os ``.lm.gz`` de cada caso;
* ``python run.py memoria``: para cada caso, num processo novo, memória a mais (pickle, como no
  EXP-059, e ``lm.load`` do motor), tamanho do ``.lm.gz`` e tempo de carga pelo motor;
* ``python run.py validar``: grade α × β para Dβ e D2-k; escolha do candidato;
* ``python run.py testar``: G0 e Dp (do EXP-059), C e D2 sem poda nos três conjuntos de teste.
"""

from __future__ import annotations

import importlib.util
import json
import pickle
import statistics
import subprocess
import sys
import time
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-060")
HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
MOTOR_LM = EXPERIMENTS.parents[1] / "caderno-leitura-0.1/motor/leitorum_motor/lm.py"
ALPHAS, BETAS = (0.3, 0.5, 0.8), (2.0, 3.0, 4.0, 5.0)
D2_KS = (1, 2, 3)
VAL_SETS = ("validacao", "validacao_gnhk")
TEST_SETS = ("bressay", "gnhk", "autor")
DP = {"alpha": 0.5, "beta": 3.0}
MEMORY_MB = 300.0
TIE = 0.0005


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


r059 = _module(
    EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/run.py", "e060_r059"
)
r057 = r059.r057
tools = r059.tools
motor_lm = _module(MOTOR_LM, "e060_motor_lm")

# casos: nome → (modelo português, k) e o inglês com o mesmo k
CASES = {"Dp": ("PTPD", 1), **{f"D2-k{k}": ("PTPD2", k) for k in D2_KS}}


def pkl_path(name: str, k: int) -> Path:
    if name == "PTPD2":
        return WORK / "modelos" / (f"PTPD2-k{k}.lm.pkl" if k > 1 else "PTPD2.lm.pkl")
    return r059.lm_path(name, k)


def gz_path(name: str, k: int) -> Path:
    return WORK / "gz" / (f"{name}-k{k}.lm.gz" if k > 1 else f"{name}.lm.gz")


def load_pkl(name: str, k: int):
    with pkl_path(name, k).open("rb") as handle:
        return pickle.load(handle)


def pair(case: str) -> dict:
    pt, k = CASES[case]
    return {"PT": load_pkl(pt, k), "EN": load_pkl("ENPD", k)}


# --- escolha (testada) ------------------------------------------------------------------------


def best_point(grid: dict, prefix: str) -> dict:
    """Menor CER médio entre as chaves ``prefix a=… b=…``; empate: menor α, depois menor β."""
    keys = [key for key in grid if key.startswith(prefix + " a=")]

    def params(key):
        a, b = key.split(" a=")[1].split(" b=")
        return float(a), float(b)

    key = min(keys, key=lambda k: (grid[k]["cer"], *params(k)))
    alpha, beta = params(key)
    return {"alpha": alpha, "beta": beta, "cer": grid[key]["cer"], "borda": beta == max(BETAS)}


def choose_candidate(configs: dict, budget: float = MEMORY_MB, tie: float = TIE) -> str | None:
    """``configs[nome] = {"cer", "mb"}``: dentro do orçamento, o menor CER; empate até ``tie`` fica
    com o de menos memória. ``None`` se nenhum couber."""
    fitting = {name: c for name, c in configs.items() if c["mb"] <= budget}
    if not fitting:
        return None
    best = min(c["cer"] for c in fitting.values())
    close = [name for name, c in fitting.items() if round(c["cer"] - best, 4) <= tie]
    return min(close, key=lambda name: (fitting[name]["mb"], fitting[name]["cer"], name))


# --- construção -------------------------------------------------------------------------------


def build() -> None:
    characters = r059._characters()
    needle_list = r059._needles()
    lines, info059 = r059._texts("PTPD", needle_list)
    info = {"ptpd_paginas": info059["usadas"], "ptpd_caracteres": info059["caracteres"]}
    new_pages = new_chars = contaminated = 0
    for raw in (WORK / "corpus" / "PTNOVO.jsonl").read_text("utf-8").splitlines():
        page = json.loads(raw)
        if r057.corpus.contaminated(" ".join(page["text"].split()), needle_list):
            contaminated += 1
            continue
        new_pages += 1
        new_chars += page["chars"]
        lines.extend(page["text"].splitlines())
    info.update(
        novas_paginas=new_pages, novas_caracteres=new_chars, novas_contaminadas=contaminated
    )
    (WORK / "modelos").mkdir(parents=True, exist_ok=True)
    model = r057.lm_mod.CharLM(r059.ORDER, characters[1:])
    model.fit(lines)
    info["pico_gb"] = r057.peak_gb()
    if info["pico_gb"] > r059.MAX_LM_GB:
        raise SystemExit(f"pico de {info['pico_gb']} GB acima do limite")
    info["ngramas"] = {1: len(model.counts)}
    with pkl_path("PTPD2", 1).open("wb") as handle:
        pickle.dump(model, handle, protocol=pickle.HIGHEST_PROTOCOL)
    for k in D2_KS[1:]:
        pruned = tools.prune(model, k)
        info["ngramas"][k] = len(pruned.counts)
        with pkl_path("PTPD2", k).open("wb") as handle:
            pickle.dump(pruned, handle, protocol=pickle.HIGHEST_PROTOCOL)
    del model
    (WORK / "gz").mkdir(parents=True, exist_ok=True)
    size = motor_lm.alphabet_size(characters)
    for pt, k in CASES.values():
        for name in (pt, "ENPD"):
            if not gz_path(name, k).is_file():
                m = load_pkl(name, k)
                motor_lm.dump(gz_path(name, k), m.order, size, m.counts)
    (WORK / "modelos.json").write_text(json.dumps(info, indent=1), "utf-8")
    print(json.dumps(info), flush=True)


# --- memória e carga --------------------------------------------------------------------------


def memory_child(case: str, how: str) -> None:
    pt, k = CASES[case]
    before = r059.working_set_mb()
    start = time.perf_counter()
    if how == "pickle":
        models = [load_pkl(pt, k), load_pkl("ENPD", k)]
    else:
        size = motor_lm.alphabet_size(r059._characters())
        before = r059.working_set_mb()
        start = time.perf_counter()
        models = [motor_lm.load(gz_path(pt, k), size), motor_lm.load(gz_path("ENPD", k), size)]
    seconds = time.perf_counter() - start
    after = r059.working_set_mb()
    print(json.dumps({"mb_a_mais": round(after - before, 1), "s_carga": round(seconds, 2)}))
    del models


def memory() -> None:
    out = {}
    for case, (pt, k) in CASES.items():
        entry = {}
        for how in ("pickle", "motor"):
            done = subprocess.run(
                [sys.executable, __file__, "_memoria", case, how],
                capture_output=True,
                text=True,
                check=True,
            )
            entry[how] = json.loads(done.stdout.strip().splitlines()[-1])
        entry["gz_mb"] = round(sum(gz_path(n, k).stat().st_size for n in (pt, "ENPD")) / 1e6, 2)
        out[case] = entry
        print(case, json.dumps(entry), flush=True)
    (WORK / "memoria.json").write_text(json.dumps(out, indent=1), "utf-8")


# --- validação e teste ------------------------------------------------------------------------


def validate() -> None:
    _, _, dec = r057._support()
    characters = r059._characters()
    rows = {s: r059._probs(s) for s in VAL_SETS}
    path = WORK / "validacao.json"
    result = json.loads(path.read_text("utf-8")) if path.is_file() else {"grade": {}}
    grid = result["grade"]
    old = json.loads((r059.WORK / "validacao.json").read_text("utf-8"))["grade"]
    for beta in (2.0, 3.0):  # mesmos modelos, conjuntos e código: relidos do EXP-059
        for alpha in ALPHAS:
            grid.setdefault(f"Dp a={alpha} b={beta}", old[f"D a={alpha} b={beta}"])
    for case in CASES:
        lms = None
        for alpha in ALPHAS:
            for beta in BETAS:
                key = f"{case} a={alpha} b={beta}"
                if key in grid:
                    continue
                lms = lms or pair(case)
                entry = {}
                for name in VAL_SETS:
                    reads, seconds = r059.decode_rows(rows[name], characters, lms, alpha, beta)
                    entry[name] = r057._cer(reads, dec)
                    entry[f"s_media_{name}"] = round(statistics.fmean(seconds), 4)
                entry["cer"] = round(statistics.fmean(entry[n] for n in VAL_SETS), 4)
                grid[key] = entry
                path.write_text(json.dumps(result, indent=1), "utf-8")
                print(key, json.dumps(entry), flush=True)
        del lms
    memory_info = json.loads((WORK / "memoria.json").read_text("utf-8"))
    best = {case: best_point(grid, case) for case in CASES}
    configs = {
        c: {"cer": best[c]["cer"], "mb": memory_info[c]["pickle"]["mb_a_mais"]} for c in CASES
    }
    result["melhor"] = best
    result["candidato"] = choose_candidate(configs)
    path.write_text(json.dumps(result, indent=1), "utf-8")
    print("melhor", json.dumps(best), "candidato", result["candidato"], flush=True)


def test() -> None:
    d052, dense, dec = r057._support()
    characters = r059._characters()
    validation = json.loads((WORK / "validacao.json").read_text("utf-8"))
    candidate = validation["candidato"]
    old = json.loads((r059.WORK / "teste-medidas.json").read_text("utf-8"))
    measures = {"G0": old["G0"], "Dp": old["Dp"]}  # mesmos modelos, α e β: relidos do EXP-059
    reads_path, measures_path = WORK / "teste.json", WORK / "teste-medidas.json"
    reads = {}
    plan = {"C": candidate, "D2-k1": "D2-k1"}
    for cond, case in plan.items():
        if case is None:
            continue
        point = validation["melhor"][case]
        if case == "Dp" and (point["alpha"], point["beta"]) == (DP["alpha"], DP["beta"]):
            measures[cond] = old["Dp"]
            continue
        lms = pair(case)
        measures[cond], reads[cond] = {"caso": case, **point}, {}
        for name in TEST_SETS:
            rows, seconds = r059.decode_rows(
                r059._probs(name), characters, lms, point["alpha"], point["beta"]
            )
            reads[cond][name] = rows
            result = r057.measure(rows, seconds, d052, dense, dec)
            result["fracao_EN"] = round(sum(r["modelo"] == "EN" for r in rows) / len(rows), 4)
            measures[cond][name] = result
            reads_path.write_text(json.dumps(reads, ensure_ascii=False), "utf-8")
            measures_path.write_text(json.dumps(measures, indent=1), "utf-8")
            print(cond, name, json.dumps(result), flush=True)
        del lms
    measures_path.write_text(json.dumps(measures, indent=1), "utf-8")


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    commands = {"construir": build, "memoria": memory, "validar": validate, "testar": test}
    if args[0] == "_memoria":
        memory_child(args[1], args[2])
    else:
        commands[args[0]]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
