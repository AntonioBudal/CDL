"""EXP-064 — validação e teste dos leitores novos com o modelo de língua do site (PTPD + ENPD,
escolha por linha, feixe 8), sobre as probabilidades do ``probs.py``. Ambiente do subprojeto (Python
puro). Leituras só no D:; na saída, só números.

Uso:
* ``python decodificar.py validar``: grade α × β por condição na BRESSAY val, média das sementes;
* ``python decodificar.py testar``: guloso (g) e com o modelo de língua (d) de cada semente no
  BRESSAY 2.000, GNHK 1.918, autor 62 e LdoD 1.165; e o Dp no LdoD (o site lido das probabilidades
  do EXP-063, α 0,5, β 3).
"""

from __future__ import annotations

import importlib.util
import json
import statistics
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-064")
SITE_LDOD = Path("D:/Leitorum-DI/trabalho/exp-063/probs-site/ldod.json")
HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
FAMILIES = {"R1p": ("R1p", "R1p-s4321"), "B1": ("B1", "B1-s4321")}
ALPHAS, BETAS = (0.3, 0.5, 0.8), (1.0, 2.0, 3.0)
CHOICE_SET = "validacao"
TEST_SETS = ("bressay", "gnhk", "autor", "ldod")
DP = (0.5, 3.0)


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def choose(grid: dict, seeds: tuple[str, ...]) -> dict:
    """``grid["<semente> a=<α> b=<β>"]["validacao"]`` = CER; a regra do EXP-061 (menor CER médio;
    empate: menor α, depois menor β; semente do produto: a de menor CER nesse ponto)."""
    e61 = _module(
        EXPERIMENTS / "EXP-061-leitor-approved-com-modelo-de-lingua/harness/run.py", "e61run"
    )
    e61.ALPHAS, e61.BETAS = ALPHAS, BETAS
    return e61.choose(grid, seeds=seeds, on=CHOICE_SET)


def _probs(cond: str, name: str) -> list[dict]:
    return json.loads((WORK / f"probs-{cond}" / f"{name}.json").read_text("utf-8"))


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
    for family, seeds in FAMILIES.items():
        for cond in seeds:
            rows = _probs(cond, CHOICE_SET)
            if cond not in result["guloso"]:
                reads, _ = r059.decode_rows(rows, characters, {}, 0, 0)
                result["guloso"][cond] = r059.r057._cer(reads, dec)
            for alpha in ALPHAS:
                for beta in BETAS:
                    key = f"{cond} a={alpha} b={beta}"
                    if key in result["grade"]:
                        continue
                    reads, seconds = r059.decode_rows(rows, characters, lms, alpha, beta)
                    result["grade"][key] = {
                        CHOICE_SET: r059.r057._cer(reads, dec),
                        "s_media": round(statistics.fmean(seconds), 4),
                    }
                    path.write_text(json.dumps(result, indent=1), "utf-8")
                    print(key, json.dumps(result["grade"][key]), flush=True)
        result.setdefault("escolha", {})[family] = choose(result["grade"], seeds)
        path.write_text(json.dumps(result, indent=1), "utf-8")
        print("escolha", family, json.dumps(result["escolha"][family]), flush=True)


def test() -> None:
    r059 = _site()
    d052, dense, dec = r059.r057._support()
    characters = r059._characters()
    choices = json.loads((WORK / "validacao.json").read_text("utf-8"))["escolha"]
    lms = r059._pair("D")
    measures_path, reads_path = WORK / "teste-medidas.json", WORK / "teste.json"
    measures = json.loads(measures_path.read_text("utf-8")) if measures_path.is_file() else {}
    reads = json.loads(reads_path.read_text("utf-8")) if reads_path.is_file() else {}

    def run(key: str, name: str, rows: list[dict], models: dict, alpha, beta) -> None:
        measures.setdefault(key, {})
        reads.setdefault(key, {})
        if name in measures[key]:
            return
        out, seconds = r059.decode_rows(rows, characters, models, alpha, beta)
        result = r059.r057.measure(out, seconds, d052, dense, dec)
        if models:
            result["fracao_EN"] = round(sum(r["modelo"] == "EN" for r in out) / len(out), 4)
        measures[key][name] = result
        reads[key][name] = out
        reads_path.write_text(json.dumps(reads, ensure_ascii=False), "utf-8")
        measures_path.write_text(json.dumps(measures, indent=1), "utf-8")
        print(key, name, json.dumps(result), flush=True)

    run("Dp", "ldod", json.loads(SITE_LDOD.read_text("utf-8")), lms, *DP)
    run("G0", "ldod", json.loads(SITE_LDOD.read_text("utf-8")), {}, 0, 0)
    for family, seeds in FAMILIES.items():
        choice = choices[family]
        for cond in seeds:
            for name in TEST_SETS:
                rows = _probs(cond, name)
                run(f"{cond}/g", name, rows, {}, 0, 0)
                run(f"{cond}/d", name, rows, lms, choice["alpha"], choice["beta"])


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    {"validar": validate, "testar": test}[args[0]]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
