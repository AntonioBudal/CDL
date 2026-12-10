"""EXP-059 — H1–H3 e a decisão para o leitor do site com o modelo de língua em domínio público
podado (Dp) contra o guloso de hoje (G0); H4 e as descrições. Só números na saída.

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-059")
OUT = Path(__file__).resolve().parents[1] / "resultados.json"
H1_GAIN = 0.030
H3_MB, H3_S_PAGE = 300.0, 2.0
LINES_PER_PAGE = 30


def decide(runs: dict, cost: dict) -> dict:
    """``runs[cond][conjunto]["cer"]``; ``cost`` com ``mb`` (memória a mais) e ``s_pagina``."""
    g0, dp = runs["G0"], runs["Dp"]
    delta = {s: round(dp[s]["cer"] - g0[s]["cer"], 4) for s in ("bressay", "gnhk", "autor")}
    h1 = -delta["bressay"] >= H1_GAIN
    h2 = delta["gnhk"] <= 0
    h3 = cost["mb"] <= H3_MB and cost["s_pagina"] <= H3_S_PAGE
    if not h1:
        outcome = "sem_ganho"
    elif h2 and h3:
        outcome = "ao_site"
    elif h2:
        outcome = "formato_compacto"
    else:
        outcome = "ingles_piora"  # fora das três saídas da spec: registrado no relatório
    return {"H1": h1, "H2": h2, "H3": h3, "delta": delta, "custo": cost, "decisao": outcome}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    test = json.loads((WORK / "teste-medidas.json").read_text("utf-8"))
    validation = json.loads((WORK / "validacao.json").read_text("utf-8"))
    memory = json.loads((WORK / "memoria.json").read_text("utf-8"))
    k = validation["poda"]["k"]
    # a página soma as linhas: o tempo por página usa a média por linha (a mediana só descreve)
    s_line = max(test["Dp"][name]["s_media"] for name in ("bressay", "gnhk", "autor"))
    cost = {
        "mb": memory[str(k)]["mb_a_mais"],
        "disco_mb": memory[str(k)]["disco_mb"],
        "s_linha_media_pior_conjunto": s_line,
        "s_pagina": round(s_line * LINES_PER_PAGE, 2),
        "k": k,
    }
    result = {
        "experimento": "EXP-059",
        "nota": (
            "só números; sem texto nem imagem. Leitor: PP-OCRv6 small do site (ONNX). Validação: "
            "BRESSAY val 500 (sorteio do EXP-057) + GNHK treino 500 fora da G1. Teste: medidas do "
            "EXP-031P (BRESSAY 2.000, GNHK 1.918) e autor A2 (62)."
        ),
        "regra": {"h1_ganho": H1_GAIN, "h3_mb": H3_MB, "h3_s_pagina": H3_S_PAGE},
        "modelos_de_lingua": json.loads((WORK / "corpus" / "modelos.json").read_text("utf-8")),
        "memoria": memory,
        "validacao": validation,
        "teste": test,
        "hipoteses": decide(test, cost),
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps(result["hipoteses"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
