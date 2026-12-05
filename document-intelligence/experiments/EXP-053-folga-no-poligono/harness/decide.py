"""EXP-053 — medidas por leitor e folga (pelas ``measures`` do EXP-052), conferência do P0 com o A2,
H1–H3 e a escolha da folga. Sem numpy nem torch: lê as leituras gravadas pelo ``read.py`` (fora do
Git) e grava ``resultados.json`` só com números.

Uso: ``python decide.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-053")
_HERE = Path(__file__).resolve()
EXPERIMENTS = _HERE.parents[2]
OUT = _HERE.parents[1] / "resultados.json"

GAIN, DENSE_GAIN, OMISSIONS, NEAR = 0.03, 0.06, 0.40, 0.01
LEVELS = ("P0", "P15", "P30", "P50")
EXPECTED_P0 = {"C0": 0.5893, "R1": 0.5127}


def _module(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, EXPERIMENTS / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def decide(runs: dict) -> dict:
    """Com o R1: H1 o melhor de P15–P50 baixa o CER ≥ 3 pontos; H2 nele as densas caem ≥ 6 pontos;
    H3 nele a omissão fica abaixo de 40 %. Com H1, a medida usa a menor folga a até 1 ponto do
    melhor; sem H1, fica o P0."""
    p0 = runs["P0"]
    padded = ("P15", "P30", "P50")
    best = min(padded, key=lambda k: runs[k]["cer"])
    b = runs[best]
    h1 = round(p0["cer"] - b["cer"], 4) >= GAIN
    h2 = round(p0["cer_densas"] - b["cer_densas"], 4) >= DENSE_GAIN
    h3 = round(b["omissoes"], 4) < OMISSIONS
    chosen = "P0"
    if h1:
        chosen = next(k for k in padded if round(runs[k]["cer"] - b["cer"], 4) <= NEAR)
    return {"H1": h1, "H2": h2, "H3": h3, "melhor": best, "recorte": chosen}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    dec051 = _module("EXP-051-erro-por-tipo-de-palavra/harness/decompose.py", "exp051_decompose")
    dec052 = _module("EXP-052-recorte-das-linhas-do-autor/harness/decide.py", "exp052_decide")
    dense = set(
        json.loads(
            (EXPERIMENTS / "EXP-051-erro-por-tipo-de-palavra/resultados.json").read_text("utf-8")
        )["observacao_densidade"]["autor"][0]["ids"]
    )
    readings = json.loads((WORK / "leituras.json").read_text(encoding="utf-8"))
    table = {
        cond: {lv: dec052.measures(readings[cond][lv], dense, dec051) for lv in LEVELS}
        for cond in ("C0", "R1")
    }
    for cond, expected in EXPECTED_P0.items():
        if table[cond]["P0"]["cer"] != expected:
            raise SystemExit(f"{cond}/P0: CER {table[cond]['P0']['cer']} difere de {expected}")
    verdict = decide(table["R1"])
    result = {
        "experimento": "EXP-053",
        "nota": "só números; sem texto nem imagem. P0 = A2 do EXP-052; Pn estende os lados do "
        "polígono n % da altura para cima e para baixo antes de endireitar. Densas: EXP-051.",
        "regra": {
            "h1_ganho": GAIN,
            "h2_ganho_densas": DENSE_GAIN,
            "h3_omissoes_abaixo": OMISSIONS,
            "perto_do_melhor": NEAR,
        },
        "preparo": json.loads((WORK / "preparo.json").read_text(encoding="utf-8")),
        "medidas": table,
        "hipoteses": verdict,
    }
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(json.dumps({"medidas": table, "hipoteses": verdict}, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
