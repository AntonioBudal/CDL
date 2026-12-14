"""EXP-064 — hipóteses e decisão (só números). Lê ``teste-medidas.json`` e ``validacao.json`` do
EXP-064 e o Dp do EXP-059, e grava ``resultados.json``.

Uso: ``uv run python decide.py``
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path("D:/Leitorum-DI/trabalho/exp-064")
DP_059 = Path("D:/Leitorum-DI/trabalho/exp-059/teste-medidas.json")
OUT = HERE.parent / "resultados.json"
SEEDS = {"R1p": ("R1p", "R1p-s4321"), "B1": ("B1", "B1-s4321")}
SETS = ("bressay", "gnhk", "autor", "ldod")
GAIN = 0.010  # 1 ponto
SLACK = 0.005  # 0,5 ponto


def mean_of(measures: dict, family: str, kind: str = "d") -> dict:
    """Média das sementes, por conjunto, do CER da condição ``<semente>/<kind>``."""
    return {
        name: round(
            statistics.fmean(measures[f"{s}/{kind}"][name]["cer"] for s in SEEDS[family]), 4
        )
        for name in SETS
    }


def beats_site(cer: dict, dp: dict) -> bool:
    return cer["bressay"] <= round(dp["bressay"] - GAIN, 4) and cer["gnhk"] <= dp["gnhk"]


def hypotheses(measures: dict, dp: dict) -> dict:
    r1p, b1 = mean_of(measures, "R1p"), mean_of(measures, "B1")
    per_seed = {s: {n: measures[f"{s}/d"][n]["cer"] for n in SETS} for f in SEEDS for s in SEEDS[f]}
    h3 = (
        b1["autor"] <= round(r1p["autor"] + SLACK, 4)
        and b1["ldod"] <= round(r1p["ldod"] + SLACK, 4)
        and b1["gnhk"] <= dp["gnhk"]
        and b1["bressay"] <= round(r1p["bressay"] - GAIN, 4)
    )
    return {
        "medias": {"R1p": r1p, "B1": b1, "Dp": dp},
        "por_semente": per_seed,
        "H1": beats_site(r1p, dp),
        "H2": all(beats_site(per_seed[s], dp) for s in SEEDS["R1p"]),
        "H3": h3,
        "H4": all(beats_site(per_seed[s], dp) for s in SEEDS["B1"]),
    }


def candidate(h: dict) -> str | None:
    if h["H1"] and h["H3"] and h["H4"]:
        return "B1"
    if h["H1"] and h["H2"]:
        return "R1p"
    return None


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    measures = json.loads((WORK / "teste-medidas.json").read_text("utf-8"))
    choices = json.loads((WORK / "validacao.json").read_text("utf-8"))["escolha"]
    dp059 = json.loads(DP_059.read_text("utf-8"))["Dp"]
    dp = {name: dp059[name]["cer"] for name in ("bressay", "gnhk", "autor")}
    dp["ldod"] = measures["Dp"]["ldod"]["cer"]
    h = hypotheses(measures, dp)
    chosen = candidate(h)
    result = {
        "experimento": "EXP-064",
        "nota": "só números; leituras e pesos ficam no D:",
        "regra": {"ganho": GAIN, "folga": SLACK},
        "escolha_alpha_beta": choices,
        "gulosos": {f: mean_of(measures, f, "g") for f in SEEDS},
        "medidas": measures,
        "hipoteses": h,
        "candidato": chosen,
        "semente_produto": choices[chosen]["semente_produto"] if chosen else None,
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps({k: h[k] for k in ("H1", "H2", "H3", "H4")}), chosen)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
