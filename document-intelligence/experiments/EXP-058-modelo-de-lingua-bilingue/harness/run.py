"""EXP-058 — modelos de língua EN e M, validação e teste, sobre as probabilidades do R1 gravadas
pelo EXP-057. Ambiente do subprojeto (Python puro). Leituras só no D:; na saída, só números.

Uso:
* ``python run.py construir EN`` (ou ``M``): tira as páginas contaminadas, conta os n-gramas e
  grava ``corpus/{EN,M}.lm.pkl`` com o pico de memória (M = L2 do EXP-057 + EN);
* ``python run.py validar [P|M]``: grade α × β (feixe 8) para P (o L2 do EXP-057) e M,
  e o G, nas 500 linhas de validação;
* ``python run.py testar``: G, P, E, M e S nos três conjuntos de teste.
"""

from __future__ import annotations

import importlib.util
import json
import pickle
import statistics
import sys
import time
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-058")
EXP057_WORK = Path("D:/Leitorum-DI/trabalho/exp-057")
HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
ORDER, WIDTH = 6, 8
ALPHAS, BETAS = (0.3, 0.5, 0.8), (1.0, 2.0, 3.0, 4.0, 5.0)
TEST_SETS = ("bressay", "gnhk", "autor")
MAX_LM_GB = 3.0
LM_FILES = {
    "P": EXP057_WORK / "corpus" / "L2.lm.pkl",
    "EN": WORK / "corpus" / "EN.lm.pkl",
    "M": WORK / "corpus" / "M.lm.pkl",
}


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# o run.py do EXP-057 registra o módulo ``exp057_lm``, de que o pickle dos modelos precisa
EXP057 = EXPERIMENTS / "EXP-057-modelo-de-lingua-na-decodificacao" / "harness"
r057 = _module(EXP057 / "run.py", "exp057_run")
scored = _module(HERE / "scored.py", "exp058_scored")
d058 = _module(HERE / "decide.py", "exp058_decide")


def _load_lm(name: str):
    with LM_FILES[name].open("rb") as handle:
        return pickle.load(handle)


def _pages(path: Path, needle_list):
    for line in path.read_text("utf-8").splitlines():
        page = json.loads(line)
        yield page, r057.corpus.contaminated(" ".join(page["text"].split()), needle_list)


def build(name: str) -> None:
    characters = r057._characters()
    needle_list = r057.corpus.needles(
        r["ref"] for s in ("validacao", *TEST_SETS) for r in r057._probs(s)
    )
    sources = [WORK / "corpus" / "EN.jsonl"]
    if name == "M":
        sources.insert(0, EXP057_WORK / "corpus" / "L2.jsonl")
    model = r057.lm_mod.CharLM(ORDER, characters[1:])
    pages = kept = chars = 0
    lines = []
    for source in sources:
        for page, dirty in _pages(source, needle_list):
            pages += 1
            if dirty:
                continue
            kept += 1
            chars += page["chars"]
            lines.extend(page["text"].splitlines())
    model.fit(lines)
    peak = r057.peak_gb()
    with LM_FILES[name].open("wb") as handle:
        pickle.dump(model, handle, protocol=pickle.HIGHEST_PROTOCOL)
    info = {
        "fontes": [str(s) for s in sources],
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


def decode_rows(rows, characters, lms: dict, alpha, beta, width):
    """Decodifica cada linha. Sem modelo e ``width`` 0 é o guloso; com mais de um modelo, a escolha
    por linha (S). Devolve as leituras e os tempos."""
    out, seconds = [], []
    for row in rows:
        frames = r057.frames_of(row, characters)
        start = time.perf_counter()
        chosen = None
        if width == 0:
            text = r057.beam.greedy(frames)
        elif len(lms) == 1:
            model = next(iter(lms.values()))
            text, _ = scored.prefix_beam_scored(frames, model, alpha, beta, width)
        else:
            text, chosen, _ = scored.select(frames, lms, alpha, beta, width)
        seconds.append(time.perf_counter() - start)
        read = {"id": row["id"], "ref": row["ref"], "hyp": r057.norm(text)}
        if chosen is not None:
            read["modelo"] = chosen
        out.append(read)
    return out, seconds


def validate(names=("P", "M")) -> None:
    _, _, dec = r057._support()
    characters = r057._characters()
    rows = r057._probs("validacao")
    path = WORK / "validacao.json"
    result = json.loads(path.read_text("utf-8")) if path.is_file() else {"grade": {}}
    grid = result["grade"]

    def run(key, lms, alpha, beta, width):
        if key in grid:
            return
        reads, seconds = decode_rows(rows, characters, lms, alpha, beta, width)
        grid[key] = {
            "cer": r057._cer(reads, dec),
            "s_mediana": round(statistics.median(seconds), 4),
        }
        path.write_text(json.dumps(result, indent=1), "utf-8")
        print(key, json.dumps(grid[key]), flush=True)

    run("G", {}, 0, 0, 0)
    for name in names:
        model = _load_lm(name)
        for alpha in ALPHAS:
            for beta in BETAS:
                run(f"{name} a={alpha} b={beta}", {name: model}, alpha, beta, WIDTH)
        del model
    full = len(ALPHAS) * len(BETAS)
    result["melhor"] = {
        name: d058.choose(grid, name, BETAS)
        for name in ("P", "M")
        if sum(k.startswith(name + " ") for k in grid) == full
    }
    path.write_text(json.dumps(result, indent=1), "utf-8")
    print("melhor", json.dumps(result["melhor"]), flush=True)


def test() -> None:
    d052, dense, dec = r057._support()
    characters = r057._characters()
    best = json.loads((WORK / "validacao.json").read_text("utf-8"))["melhor"]
    p, m = best["P"], best["M"]
    reads_path, measures_path = WORK / "teste.json", WORK / "teste-medidas.json"
    reads = json.loads(reads_path.read_text("utf-8")) if reads_path.is_file() else {}
    measures = json.loads(measures_path.read_text("utf-8")) if measures_path.is_file() else {}
    conditions = [
        ("G", (), 0, 0, 0),
        ("P", ("P",), p["alpha"], p["beta"], WIDTH),
        ("E", ("EN",), p["alpha"], p["beta"], WIDTH),
        ("M", ("M",), m["alpha"], m["beta"], WIDTH),
        ("S", ("P", "EN"), p["alpha"], p["beta"], WIDTH),
    ]
    for cond, names, alpha, beta, width in conditions:
        if cond in measures and all(s in measures[cond] for s in TEST_SETS):
            continue
        lms = {name: _load_lm(name) for name in names}
        reads.setdefault(cond, {})
        measures.setdefault(cond, {})
        for name in TEST_SETS:
            rows, seconds = decode_rows(r057._probs(name), characters, lms, alpha, beta, width)
            reads[cond][name] = rows
            result = r057.measure(rows, seconds, d052, dense, dec)
            if cond == "S":
                result["fracao_E"] = round(
                    sum(r["modelo"] == "EN" for r in rows) / max(1, len(rows)), 4
                )
            measures[cond][name] = result
            reads_path.write_text(json.dumps(reads, ensure_ascii=False), "utf-8")
            measures_path.write_text(json.dumps(measures, indent=1), "utf-8")
            print(cond, name, json.dumps(result), flush=True)
        del lms
    exp057 = json.loads((EXP057_WORK / "teste-medidas.json").read_text("utf-8"))
    for name in TEST_SETS:
        same = measures["G"][name]["cer"] == exp057["G"][name]["cer"]
        print("G repete o EXP-057 em", name, same, flush=True)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    if args[0] == "construir":
        build(args[1])
    elif args[0] == "validar":
        validate(tuple(args[1:]) or ("P", "M"))
    elif args[0] == "testar":
        test()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
