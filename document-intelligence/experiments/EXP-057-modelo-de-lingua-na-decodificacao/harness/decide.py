"""EXP-057 — H1–H3 e a decisão, a partir das medidas do guloso (G) e da condição com modelo de
língua escolhida na validação (LM). Só números na saída.

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-057")
OUT = Path(__file__).resolve().parents[1] / "resultados.json"
H1_GAIN, H2_GAIN, H3_LOSS = 0.015, 0.015, 0.010


def decide(runs: dict) -> dict:
    """H1 BRESSAY ≥ 1,5 ponto melhor; H2 autor ≥ 1,5 ponto melhor; H3 GNHK no máximo 1,0 pior."""
    g, lm = runs["G"], runs["LM"]
    gain = {k: round(g[k]["cer"] - lm[k]["cer"], 4) for k in ("bressay", "autor", "gnhk")}
    h1 = gain["bressay"] >= H1_GAIN
    h2 = gain["autor"] >= H2_GAIN
    h3 = -gain["gnhk"] <= H3_LOSS
    if h1 and h3:
        outcome = "receita"
    elif h1:
        outcome = "so_portugues"
    else:
        outcome = "sem_ganho"
    return {"H1": h1, "H2": h2, "H3": h3, "ganho": gain, "decisao": outcome}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    test = json.loads((WORK / "teste-medidas.json").read_text("utf-8"))
    validation = json.loads((WORK / "validacao.json").read_text("utf-8"))
    chosen = validation["escolha"]
    runs = {"G": test["G"], "LM": test[chosen["corpus"]]}
    result = {
        "experimento": "EXP-057",
        "nota": (
            "só números; sem texto nem imagem. Validação: 500 linhas do BRESSAY val (semente "
            "exp-057). Teste: medidas do EXP-031P (BRESSAY 2.000, GNHK 1.918) e autor A2 (62)."
        ),
        "regra": {"h1_ganho": H1_GAIN, "h2_ganho": H2_GAIN, "h3_perda_max": H3_LOSS},
        "modelos_de_lingua": {
            n: json.loads((WORK / "corpus" / f"{n}.lm.json").read_text("utf-8"))
            for n in ("L1", "L2")
        },
        "validacao": validation,
        "teste": test,
        "hipoteses": decide(runs),
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps(result["hipoteses"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
