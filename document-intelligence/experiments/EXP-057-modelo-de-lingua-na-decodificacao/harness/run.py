"""EXP-057 — modelos de língua, validação e teste, sobre as probabilidades gravadas pelo
``probs.py``. Ambiente do subprojeto (Python puro). Leituras só no D:; na saída, só números.

Uso:
* ``python run.py construir L1`` (ou ``L2``): tira as páginas contaminadas, conta os n-gramas e
  grava
  ``corpus/{L}.lm.pkl`` com o pico de memória;
* ``python run.py validar``: grade α × β (feixe 8) para L1 e L2, e o F, nas 500 linhas de validação;
* ``python run.py testar``: G, F, L1 e L2 (cada um com a sua melhor combinação) nos três conjuntos.
"""

from __future__ import annotations

import ctypes
import importlib.util
import json
import pickle
import statistics
import sys
import time
import unicodedata
from ctypes import wintypes
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-057")
HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
ORDER, WIDTH = 6, 8
ALPHAS, BETAS = (0.3, 0.5, 0.8, 1.2), (0.0, 1.0, 2.0)
TEST_SETS = ("bressay", "gnhk", "autor")
ACCENTED = set("áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ")
MAX_LM_GB = 3.0


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # o pickle do modelo de língua acha a classe pelo nome do módulo
    spec.loader.exec_module(module)
    return module


lm_mod = _module(HERE / "lm.py", "exp057_lm")
beam = _module(HERE / "beam.py", "exp057_beam")
corpus = _module(HERE / "corpus.py", "exp057_corpus")


def norm(text: str) -> str:
    """A normalização do ``evaluate.py`` do EXP-031P (copiada: aquele módulo importa torch)."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def accent_errors(ref: str, hyp: str) -> int:
    """Os acentos da referência que saíram errados, pelo alinhamento do ``align`` do EXP-031P."""
    n, m = len(ref), len(hyp)
    d = [list(range(m + 1))] + [[i] + [0] * m for i in range(1, n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(
                d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1])
            )
    wrong = 0
    i, j = n, m
    while i > 0 and j > 0:
        if d[i][j] == d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            if ref[i - 1] in ACCENTED and ref[i - 1] != hyp[j - 1]:
                wrong += 1
            i, j = i - 1, j - 1
        elif d[i][j] == d[i - 1][j] + 1:
            wrong += ref[i - 1] in ACCENTED
            i -= 1
        else:
            j -= 1
    return wrong + sum(1 for c in ref[:i] if c in ACCENTED)


def peak_gb() -> float:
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
    return round(counters.PeakWorkingSetSize / 1e9, 3)


def _probs(name: str) -> list[dict]:
    return json.loads((WORK / "probs" / f"{name}.json").read_text("utf-8"))


def _characters() -> list[str]:
    return json.loads((WORK / "probs" / "characters.json").read_text("utf-8"))


def frames_of(row, characters):
    return [
        (b, [(characters[i], p) for i, p in zip(idx, ps, strict=True)])
        for b, idx, ps in row["frames"]
    ]


def decode_rows(rows, characters, model, alpha, beta, width):
    """Decodifica cada linha; ``width`` 0 é o guloso. Devolve as leituras e os tempos."""
    out, seconds = [], []
    for row in rows:
        frames = frames_of(row, characters)
        start = time.perf_counter()
        if width == 0:
            text = beam.greedy(frames)
        else:
            text = beam.prefix_beam(frames, model, alpha, beta, width)
        seconds.append(time.perf_counter() - start)
        out.append({"id": row["id"], "ref": row["ref"], "hyp": norm(text)})
    return out, seconds


def measure(rows, seconds, d052, dense, dec) -> dict:
    result = d052.measures(rows, dense, dec)
    accents = sum(1 for r in rows for c in r["ref"] if c in ACCENTED)
    wrong = sum(accent_errors(r["ref"], r["hyp"]) for r in rows)
    result["acentos"] = round(wrong / accents, 4) if accents else None
    result["s_mediana"] = round(statistics.median(seconds), 4)
    result["s_media"] = round(statistics.fmean(seconds), 4)
    return result


def _cer(rows, dec) -> float:
    chars = sum(len(r["ref"]) for r in rows)
    return round(sum(dec.distance(r["ref"], r["hyp"]) for r in rows) / max(1, chars), 4)


def _load_lm(name: str):
    with (WORK / "corpus" / f"{name}.lm.pkl").open("rb") as handle:
        return pickle.load(handle)


def build(name: str) -> None:
    characters = _characters()
    needle_list = corpus.needles(r["ref"] for s in ("validacao", *TEST_SETS) for r in _probs(s))
    model = lm_mod.CharLM(ORDER, characters[1:])
    pages = kept = chars = 0
    lines = []
    for line in (WORK / "corpus" / f"{name}.jsonl").read_text("utf-8").splitlines():
        page = json.loads(line)
        pages += 1
        flat = " ".join(page["text"].split())
        if corpus.contaminated(flat, needle_list):
            continue
        kept += 1
        chars += page["chars"]
        lines.extend(page["text"].splitlines())
    model.fit(lines)
    peak = peak_gb()
    with (WORK / "corpus" / f"{name}.lm.pkl").open("wb") as handle:
        pickle.dump(model, handle, protocol=pickle.HIGHEST_PROTOCOL)
    info = {
        "paginas": pages,
        "paginas_usadas": kept,
        "paginas_contaminadas": pages - kept,
        "caracteres": chars,
        "ngramas": len(model.counts),
        "contextos": len(model.stats),
        "ordem": ORDER,
        "pico_gb": peak,
    }
    (WORK / "corpus" / f"{name}.lm.json").write_text(json.dumps(info, indent=1), "utf-8")
    print(name, json.dumps(info), flush=True)
    if peak > MAX_LM_GB:
        raise SystemExit(f"pico de {peak} GB acima de {MAX_LM_GB} GB: baixar a ordem")


def _support():
    d052 = _module(EXPERIMENTS / "EXP-052-recorte-das-linhas-do-autor/harness/decide.py", "d052")
    dec = _module(EXPERIMENTS / "EXP-051-erro-por-tipo-de-palavra/harness/decompose.py", "d051")
    dense = set(
        json.loads(
            (EXPERIMENTS / "EXP-051-erro-por-tipo-de-palavra/resultados.json").read_text("utf-8")
        )["observacao_densidade"]["autor"][0]["ids"]
    )
    return d052, dense, dec


def validate() -> None:
    _, _, dec = _support()
    characters = _characters()
    rows = _probs("validacao")
    path = WORK / "validacao.json"
    result = json.loads(path.read_text("utf-8")) if path.is_file() else {"grade": {}}
    grid = result["grade"]

    def run(key, model, alpha, beta, width):
        if key in grid:
            return
        reads, seconds = decode_rows(rows, characters, model, alpha, beta, width)
        grid[key] = {
            "cer": _cer(reads, dec),
            "s_mediana": round(statistics.median(seconds), 4),
        }
        path.write_text(json.dumps(result, indent=1), "utf-8")
        print(key, json.dumps(grid[key]), flush=True)

    run("G", None, 0, 0, 0)
    run("F", None, 0, 0, WIDTH)
    for name in ("L1", "L2"):
        model = _load_lm(name)
        for alpha in ALPHAS:
            for beta in BETAS:
                run(f"{name} a={alpha} b={beta}", model, alpha, beta, WIDTH)
        del model
    best = {}
    for name in ("L1", "L2"):
        keys = [k for k in grid if k.startswith(name + " ")]
        key = min(keys, key=lambda k: (grid[k]["cer"], float(k.split("a=")[1].split()[0])))
        alpha = float(key.split("a=")[1].split()[0])
        beta = float(key.split("b=")[1])
        best[name] = {"alpha": alpha, "beta": beta, "cer": grid[key]["cer"]}
    winner = min(("L1", "L2"), key=lambda n: (best[n]["cer"], n))
    result["melhor"] = best
    result["escolha"] = {"corpus": winner, **best[winner]}
    path.write_text(json.dumps(result, indent=1), "utf-8")
    print("escolha", json.dumps(result["escolha"]), flush=True)


def test() -> None:
    d052, dense, dec = _support()
    characters = _characters()
    validation = json.loads((WORK / "validacao.json").read_text("utf-8"))
    reads_path, measures_path = WORK / "teste.json", WORK / "teste-medidas.json"
    reads = json.loads(reads_path.read_text("utf-8")) if reads_path.is_file() else {}
    measures = json.loads(measures_path.read_text("utf-8")) if measures_path.is_file() else {}
    conditions = [("G", None, 0, 0, 0), ("F", None, 0, 0, WIDTH)]
    for name in ("L1", "L2"):
        best = validation["melhor"][name]
        conditions.append((name, name, best["alpha"], best["beta"], WIDTH))
    for cond, lm_name, alpha, beta, width in conditions:
        if cond in measures and all(s in measures[cond] for s in TEST_SETS):
            continue
        model = _load_lm(lm_name) if lm_name else None
        reads.setdefault(cond, {})
        measures.setdefault(cond, {})
        for name in TEST_SETS:
            rows, seconds = decode_rows(_probs(name), characters, model, alpha, beta, width)
            reads[cond][name] = rows
            measures[cond][name] = measure(rows, seconds, d052, dense, dec)
            reads_path.write_text(json.dumps(reads, ensure_ascii=False), "utf-8")
            measures_path.write_text(json.dumps(measures, indent=1), "utf-8")
            print(cond, name, json.dumps(measures[cond][name]), flush=True)
        del model


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    if args[0] == "construir":
        build(args[1])
    elif args[0] == "validar":
        validate()
    elif args[0] == "testar":
        test()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
