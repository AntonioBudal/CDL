"""EXP-061 — H1–H3 e a decisão para o E1 com o modelo de língua (E1d) contra o motor de hoje (Dp);
H4 e descrições. Só números.

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-061")
EXP059 = Path("D:/Leitorum-DI/trabalho/exp-059")
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "resultados.json"
SEEDS = ("s1234", "s4321")
SETS = ("bressay", "gnhk", "autor")
H1_GAIN = 0.01
LINES_PER_PAGE = 30
R1_LM_BRESSAY = 0.154  # EXP-057/058, só descreve


def mean_seeds(measures: dict, cond: str, seeds=SEEDS) -> dict:
    """CER médio das sementes por conjunto: ``measures["<cond>-<semente>"][conjunto]["cer"]``."""
    return {
        s: round(statistics.fmean(measures[f"{cond}-{seed}"][s]["cer"] for seed in seeds), 4)
        for s in SETS
    }


def passes(cer: dict, dp: dict) -> tuple[bool, bool]:
    h1 = round(cer["bressay"] - dp["bressay"], 4) <= -H1_GAIN
    h2 = round(cer["gnhk"] - dp["gnhk"], 4) <= 0
    return h1, h2


def decide(measures: dict, dp: dict, seeds=SEEDS) -> dict:
    """``dp[conjunto]`` = CER do motor de hoje; ``measures`` com ``E1d-<semente>``."""
    mean = mean_seeds(measures, "E1d", seeds)
    h1, h2 = passes(mean, dp)
    alone = {
        seed: passes({s: measures[f"E1d-{seed}"][s]["cer"] for s in SETS}, dp) for seed in seeds
    }
    h3 = all(a and b for a, b in alone.values())
    if h1 and h2 and h3:
        outcome = "propor_feature"
    elif h1 and h2:
        outcome = "depende_da_semente"
    else:
        outcome = "motor_fica"
    return {
        "E1d_media": mean,
        "delta": {s: round(mean[s] - dp[s], 4) for s in SETS},
        "por_semente": {seed: {"H1": a, "H2": b} for seed, (a, b) in alone.items()},
        "H1": h1,
        "H2": h2,
        "H3": h3,
        "decisao": outcome,
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    test = json.loads((WORK / "teste-medidas.json").read_text("utf-8"))
    old = json.loads((EXP059 / "teste-medidas.json").read_text("utf-8"))
    dp = {s: old["Dp"][s]["cer"] for s in SETS}
    g0 = {s: old["G0"][s]["cer"] for s in SETS}
    validation = json.loads((WORK / "validacao.json").read_text("utf-8"))
    s_line = max(test[f"E1d-{seed}"][s]["s_media"] for seed in SEEDS for s in SETS)
    hypotheses = decide(test, dp)
    e1g = mean_seeds(test, "E1g")
    result = {
        "experimento": "EXP-061",
        "nota": (
            "só números; sem texto nem imagem. E1 do EXP-056 (só APPROVED) exportado para ONNX "
            "e lido com o preparo do motor; G0 e Dp relidos do EXP-059."
        ),
        "regra": {"h1_ganho": H1_GAIN, "h2_perda": 0.0},
        "exportacao": json.loads((HERE.parent / "export.json").read_text("utf-8")),
        "probs": {
            seed: json.loads((WORK / f"probs-{seed}" / "probs-info.json").read_text("utf-8"))
            for seed in SEEDS
        },
        "validacao": validation,
        "teste": test,
        "referencia": {"G0": g0, "Dp": dp, "R1_com_lm_bressay": R1_LM_BRESSAY},
        "descreve": {
            "E1g_media": e1g,
            "E1g_menos_G0": {s: round(e1g[s] - g0[s], 4) for s in SETS},
            "ganho_lm_E1": {s: round(hypotheses["E1d_media"][s] - e1g[s], 4) for s in SETS},
            "ganho_lm_site": {s: round(dp[s] - g0[s], 4) for s in SETS},
            "s_linha_media_pior": s_line,
            "s_pagina": round(s_line * LINES_PER_PAGE, 2),
        },
        "hipoteses": hypotheses,
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps(hypotheses, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
