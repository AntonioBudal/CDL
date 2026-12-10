"""EXP-059 — modelos de língua em domínio público, poda, memória, validação e teste, sobre as
probabilidades do leitor do site gravadas pelo ``probs.py``. Ambiente do subprojeto (Python puro).
Leituras só no D:; na saída, só números.

Uso:
* ``python run.py construir``: PTPD (L1 do EXP-057 só com as páginas em domínio público) e ENPD,
  sem as páginas contaminadas, e as podas k ∈ {2, 3, 5};
* ``python run.py memoria``: para cada k, num processo novo, a memória a mais para carregar os dois
  modelos e o tamanho em disco;
* ``python run.py validar [D|W]``: grade α × β para D (PTPD + ENPD) e W (L2 + EN), e a poda;
* ``python run.py testar``: G0, D, Dp e W nos três conjuntos de teste.
"""

from __future__ import annotations

import ctypes
import importlib.util
import json
import pickle
import statistics
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-059")
EXP057_WORK = Path("D:/Leitorum-DI/trabalho/exp-057")
EXP058_WORK = Path("D:/Leitorum-DI/trabalho/exp-058")
HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
ORDER, WIDTH = 6, 8
ALPHAS, BETAS = (0.3, 0.5, 0.8), (1.0, 2.0, 3.0)
KS = (2, 3, 5)
VAL_SETS = ("validacao", "validacao_gnhk")
TEST_SETS = ("bressay", "gnhk", "autor")
MAX_LM_GB = 3.0
C0_REFERENCE = {"bressay": 0.299, "gnhk": 0.151, "autor": 0.589}
C0_TOLERANCE = 0.005


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# o run.py do EXP-057 registra o módulo ``exp057_lm``, de que o pickle dos modelos precisa
r057 = _module(
    EXPERIMENTS / "EXP-057-modelo-de-lingua-na-decodificacao/harness/run.py", "exp057_run"
)
scored = _module(EXPERIMENTS / "EXP-058-modelo-de-lingua-bilingue/harness/scored.py", "e058_scored")
d058 = _module(EXPERIMENTS / "EXP-058-modelo-de-lingua-bilingue/harness/decide.py", "e058_decide")
tools = _module(HERE / "lmtools.py", "exp059_lmtools")


def lm_path(name: str, k: int = 1) -> Path:
    fixed = {"L2": EXP057_WORK / "corpus" / "L2.lm.pkl", "EN": EXP058_WORK / "corpus" / "EN.lm.pkl"}
    if name in fixed:
        return fixed[name]
    suffix = "" if k == 1 else f"-k{k}"
    return WORK / "modelos" / f"{name}{suffix}.lm.pkl"


def load_lm(name: str, k: int = 1):
    with lm_path(name, k).open("rb") as handle:
        return pickle.load(handle)


def _probs(name: str) -> list[dict]:
    return json.loads((WORK / "probs" / f"{name}.json").read_text("utf-8"))


def _characters() -> list[str]:
    return json.loads((WORK / "probs" / "characters.json").read_text("utf-8"))


def working_set_mb() -> float:
    class Counters(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    counters = Counters()
    counters.cb = ctypes.sizeof(Counters)
    kernel32 = ctypes.windll.kernel32
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    info = kernel32.K32GetProcessMemoryInfo
    info.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    info.restype = wintypes.BOOL
    if not info(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
        raise OSError("GetProcessMemoryInfo falhou")
    return counters.WorkingSetSize / 1e6


# --- construção -----------------------------------------------------------------------------------


def _needles():
    return r057.corpus.needles(r["ref"] for s in (*VAL_SETS, *TEST_SETS) for r in _probs(s))


def _texts(name: str, needle_list) -> tuple[list[str], dict]:
    if name == "PTPD":
        licences = json.loads((WORK / "corpus" / "L1-categorias.json").read_text("utf-8"))
        source = EXP057_WORK / "corpus" / "L1.jsonl"
    else:
        licences = None
        source = WORK / "corpus" / "ENPD.jsonl"
    lines, info = [], {"paginas": 0, "fora_do_dominio_publico": 0, "contaminadas": 0, "usadas": 0}
    chars = 0
    for raw in source.read_text("utf-8").splitlines():
        page = json.loads(raw)
        info["paginas"] += 1
        if licences is not None and not licences[page["title"]]["licenca"]:
            info["fora_do_dominio_publico"] += 1
            continue
        if r057.corpus.contaminated(" ".join(page["text"].split()), needle_list):
            info["contaminadas"] += 1
            continue
        info["usadas"] += 1
        chars += page["chars"]
        lines.extend(page["text"].splitlines())
    info["caracteres"] = chars
    return lines, info


def build() -> None:
    characters = _characters()
    needle_list = _needles()
    (WORK / "modelos").mkdir(parents=True, exist_ok=True)
    summary_path = WORK / "corpus" / "modelos.json"
    summary = json.loads(summary_path.read_text("utf-8")) if summary_path.is_file() else {}
    for name in ("PTPD", "ENPD"):
        lines, info = _texts(name, needle_list)
        model = r057.lm_mod.CharLM(ORDER, characters[1:])
        model.fit(lines)
        info["pico_gb"] = r057.peak_gb()
        if info["pico_gb"] > MAX_LM_GB:
            raise SystemExit(f"{name}: pico de {info['pico_gb']} GB acima de {MAX_LM_GB} GB")
        info["ngramas"] = {1: len(model.counts)}
        with lm_path(name).open("wb") as handle:
            pickle.dump(model, handle, protocol=pickle.HIGHEST_PROTOCOL)
        for k in KS:
            pruned = tools.prune(model, k)
            info["ngramas"][k] = len(pruned.counts)
            with lm_path(name, k).open("wb") as handle:
                pickle.dump(pruned, handle, protocol=pickle.HIGHEST_PROTOCOL)
            del pruned
        summary[name] = info
        summary_path.write_text(json.dumps(summary, indent=1), "utf-8")
        print(name, json.dumps(info), flush=True)
        del model


# --- memória --------------------------------------------------------------------------------------


def memory_child(k: int) -> None:
    """Num processo novo: memória antes e depois de carregar PTPD e ENPD com a poda ``k``."""
    before = working_set_mb()
    models = [load_lm("PTPD", k), load_lm("ENPD", k)]
    after = working_set_mb()
    disk = sum(lm_path(n, k).stat().st_size for n in ("PTPD", "ENPD")) / 1e6
    print(json.dumps({"mb_a_mais": round(after - before, 1), "disco_mb": round(disk, 1)}))
    del models


def memory() -> None:
    out = {}
    for k in (1, *KS):
        result = subprocess.run(
            [sys.executable, __file__, "_memoria", str(k)],
            capture_output=True,
            text=True,
            check=True,
        )
        out[str(k)] = json.loads(result.stdout.strip().splitlines()[-1])
        print(k, json.dumps(out[str(k)]), flush=True)
    (WORK / "memoria.json").write_text(json.dumps(out, indent=1), "utf-8")


# --- decodificação --------------------------------------------------------------------------------


def decode_rows(rows, characters, lms: dict, alpha, beta):
    """Sem modelo é o guloso; com modelos, a escolha por linha. Devolve leituras e tempos."""
    out, seconds = [], []
    for row in rows:
        frames = r057.frames_of(row, characters)
        start = time.perf_counter()
        chosen = None
        if not lms:
            text = r057.beam.greedy(frames)
        else:
            text, chosen, _ = scored.select(frames, lms, alpha, beta, WIDTH)
        seconds.append(time.perf_counter() - start)
        read = {"id": row["id"], "ref": row["ref"], "hyp": r057.norm(text)}
        if chosen is not None:
            read["modelo"] = chosen
        out.append(read)
    return out, seconds


def _pair(kind: str, k: int = 1) -> dict:
    if kind == "D":
        return {"PT": load_lm("PTPD", k), "EN": load_lm("ENPD", k)}
    return {"PT": load_lm("L2"), "EN": load_lm("EN")}


def validate(kinds=("D", "W")) -> None:
    _, _, dec = r057._support()
    characters = _characters()
    rows = {s: _probs(s) for s in VAL_SETS}
    path = WORK / "validacao.json"
    result = json.loads(path.read_text("utf-8")) if path.is_file() else {"grade": {}}
    grid = result["grade"]

    def run(key, lms, alpha, beta):
        if key in grid:
            return
        entry = {}
        for name in VAL_SETS:
            reads, seconds = decode_rows(rows[name], characters, lms, alpha, beta)
            entry[name] = r057._cer(reads, dec)
            entry[f"s_mediana_{name}"] = round(statistics.median(seconds), 4)
        entry["cer"] = round(statistics.fmean(entry[n] for n in VAL_SETS), 4)
        grid[key] = entry
        path.write_text(json.dumps(result, indent=1), "utf-8")
        print(key, json.dumps(entry), flush=True)

    run("G0", {}, 0, 0)
    for kind in kinds:
        lms = _pair(kind)
        for alpha in ALPHAS:
            for beta in BETAS:
                run(f"{kind} a={alpha} b={beta}", lms, alpha, beta)
        del lms
    full = len(ALPHAS) * len(BETAS)
    done = [n for n in ("D", "W") if sum(key.startswith(n + " ") for key in grid) == full]
    best = {kind: d058.choose(grid, kind, BETAS) for kind in done}
    result["melhor"] = best
    path.write_text(json.dumps(result, indent=1), "utf-8")
    if "D" not in best:
        print("melhor", json.dumps(best), flush=True)
        return
    d = best["D"]
    cer_by_k = {1: d["cer"]}
    for k in KS:
        key = f"Dp k={k} a={d['alpha']} b={d['beta']}"
        run(key, _pair("D", k), d["alpha"], d["beta"])
        cer_by_k[k] = grid[key]["cer"]
    result["melhor"] = best
    result["poda"] = {"cer_por_k": cer_by_k, "k": tools.choose_k(cer_by_k)}
    path.write_text(json.dumps(result, indent=1), "utf-8")
    print("melhor", json.dumps(best), "poda", json.dumps(result["poda"]), flush=True)


def test() -> None:
    d052, dense, dec = r057._support()
    characters = _characters()
    validation = json.loads((WORK / "validacao.json").read_text("utf-8"))
    d, w, k = validation["melhor"]["D"], validation["melhor"]["W"], validation["poda"]["k"]
    reads_path, measures_path = WORK / "teste.json", WORK / "teste-medidas.json"
    reads = json.loads(reads_path.read_text("utf-8")) if reads_path.is_file() else {}
    measures = json.loads(measures_path.read_text("utf-8")) if measures_path.is_file() else {}
    conditions = [
        ("G0", None, 1, 0, 0),
        ("D", "D", 1, d["alpha"], d["beta"]),
        ("Dp", "D", k, d["alpha"], d["beta"]),
        ("W", "W", 1, w["alpha"], w["beta"]),
    ]
    for cond, kind, kk, alpha, beta in conditions:
        if cond in measures and all(s in measures[cond] for s in TEST_SETS):
            continue
        lms = _pair(kind, kk) if kind else {}
        reads.setdefault(cond, {})
        measures.setdefault(cond, {})
        for name in TEST_SETS:
            rows, seconds = decode_rows(_probs(name), characters, lms, alpha, beta)
            reads[cond][name] = rows
            result = r057.measure(rows, seconds, d052, dense, dec)
            if lms:
                result["fracao_EN"] = round(
                    sum(r["modelo"] == "EN" for r in rows) / max(1, len(rows)), 4
                )
            measures[cond][name] = result
            reads_path.write_text(json.dumps(reads, ensure_ascii=False), "utf-8")
            measures_path.write_text(json.dumps(measures, indent=1), "utf-8")
            print(cond, name, json.dumps(result), flush=True)
        del lms
    check = {}
    for name in TEST_SETS:
        diff = round(measures["G0"][name]["cer"] - C0_REFERENCE[name], 4)
        check[name] = {
            "g0": measures["G0"][name]["cer"],
            "c0_anterior": C0_REFERENCE[name],
            "diferenca": diff,
            "dentro": abs(diff) <= C0_TOLERANCE,
        }
    (WORK / "conferencia-c0.json").write_text(json.dumps(check, indent=1), "utf-8")
    print("conferência do C0", json.dumps(check), flush=True)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    if args[0] == "construir":
        build()
    elif args[0] == "memoria":
        memory()
    elif args[0] == "_memoria":
        memory_child(int(args[1]))
    elif args[0] == "validar":
        validate(tuple(args[1:]) or ("D", "W"))
    elif args[0] == "testar":
        test()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
