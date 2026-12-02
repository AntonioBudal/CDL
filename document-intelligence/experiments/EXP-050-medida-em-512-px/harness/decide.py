"""EXP-050 — piora de cada leitor por nível em relação aos números originais (C0 do EXP-031P, R1 do
EXP-048), H1–H3 e a regra de decisão da spec. Sem torch: lê os ``resultados.json`` de cada nível e
grava ``resultados.json`` do experimento (só números).

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-050")
_HERE = Path(__file__).resolve()
EXPERIMENTS = _HERE.parents[2]
OUT = _HERE.parents[1] / "resultados.json"

SOME, MOST = 0.05, 0.17
LEVELS = ("512", "384")
SETS = ("bressay", "gnhk", "autor")


def worsening(original: dict, level: dict) -> dict[str, float]:
    return {s: round(level[s]["cer"] - original[s]["cer"], 4) for s in SETS}


def decide(original: dict, at512: dict) -> dict:
    """Com o R1: H1 piora no BRESSAY ≥ 5 pontos; H2 ≥ 17 pontos; H3 piora no GNHK ≥ 5 pontos."""
    w = worsening(original, at512)
    h1, h2, h3 = w["bressay"] >= SOME, w["bressay"] >= MOST, w["gnhk"] >= SOME
    if h2:
        verdict = "o tamanho explica a maior parte"
    elif h1 or h3:
        verdict = "o tamanho explica uma parte"
    else:
        verdict = "o tamanho não explica o autor"
    return {"H1": h1, "H2": h2, "H3": h3, "piora_512": w, "decisao": verdict}


def originals() -> dict[str, dict]:
    def read(path: str) -> dict:
        return json.loads((EXPERIMENTS / path).read_text(encoding="utf-8"))

    c0 = read("EXP-031P-quais-fontes-ajudam/resultados.json")["condicoes"]["C0"]["medidas"]
    r1 = read("EXP-048-g1-taxa-menor/resultados.json")["execucoes"]["R1"]["medidas"]
    return {"C0": c0, "R1": r1}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    base = originals()
    levels = {
        lv: json.loads((WORK / f"n{lv}" / "resultados.json").read_text(encoding="utf-8"))
        for lv in LEVELS
    }
    verdict = decide(base["R1"], levels["512"]["R1"])
    result = {
        "experimento": "EXP-050",
        "nota": "só medidas; sem texto. Linhas reduzidas pelo fator da página (Lanczos, sem "
        "ampliar). Originais: C0 do EXP-031P, R1 (semente 1234) do EXP-048.",
        "regra": {"h1_h3_piora": SOME, "h2_piora": MOST},
        "preparo": json.loads((WORK / "preparo.json").read_text(encoding="utf-8")),
        "original": base,
        "niveis": levels,
        "piora": {
            lv: {cond: worsening(base[cond], levels[lv][cond]) for cond in ("C0", "R1")}
            for lv in LEVELS
        },
        "hipoteses": verdict,
    }
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(json.dumps({"piora": result["piora"], "hipoteses": verdict}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
