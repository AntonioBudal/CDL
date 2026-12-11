"""EXP-060 — H1–H3 e a decisão para o candidato C contra o Dp do motor; H4 e descrições. Só números.

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-060")
OUT = Path(__file__).resolve().parents[1] / "resultados.json"
H1_GAIN, H2_LOSS = 0.005, 0.002
H3_MB, H3_LOAD_S, H3_S_PAGE = 300.0, 1.0, 2.0
LINES_PER_PAGE = 30


def decide(runs: dict, cost: dict) -> dict:
    """``runs[cond][conjunto]["cer"]`` para Dp e C; ``cost`` com ``mb``, ``s_carga``,
    ``s_carga_dp`` e ``s_pagina``. Sem candidato (``C`` ausente), nada passa."""
    if "C" not in runs:
        return {"H1": False, "H2": False, "H3": False, "decisao": "motor_fica"}
    dp, c = runs["Dp"], runs["C"]
    delta = {s: round(c[s]["cer"] - dp[s]["cer"], 4) for s in ("bressay", "gnhk", "autor")}
    h1 = -delta["bressay"] >= H1_GAIN
    h2 = delta["gnhk"] <= H2_LOSS
    h3 = (
        cost["mb"] <= H3_MB
        and round(cost["s_carga"] - cost["s_carga_dp"], 2) <= H3_LOAD_S
        and cost["s_pagina"] <= H3_S_PAGE
    )
    outcome = "trocar_modelos" if (h1 and h2 and h3) else "motor_fica"
    return {"H1": h1, "H2": h2, "H3": h3, "delta": delta, "custo": cost, "decisao": outcome}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    test = json.loads((WORK / "teste-medidas.json").read_text("utf-8"))
    validation = json.loads((WORK / "validacao.json").read_text("utf-8"))
    memory = json.loads((WORK / "memoria.json").read_text("utf-8"))
    case = validation["candidato"]
    cost = {}
    if case is not None:
        s_line = max(test["C"][s]["s_media"] for s in ("bressay", "gnhk", "autor"))
        cost = {
            "caso": case,
            "mb": memory[case]["pickle"]["mb_a_mais"],
            "mb_motor": memory[case]["motor"]["mb_a_mais"],
            "gz_mb": memory[case]["gz_mb"],
            "s_carga": memory[case]["motor"]["s_carga"],
            "s_carga_dp": memory["Dp"]["motor"]["s_carga"],
            "s_linha_media_pior_conjunto": s_line,
            "s_pagina": round(s_line * LINES_PER_PAGE, 2),
        }
    result = {
        "experimento": "EXP-060",
        "nota": (
            "só números; sem texto nem imagem. Probabilidades do leitor do site do EXP-059; "
            "G0 e Dp relidos do EXP-059 (mesmos modelos, α e β)."
        ),
        "regra": {
            "h1_ganho": H1_GAIN,
            "h2_perda": H2_LOSS,
            "h3_mb": H3_MB,
            "h3_carga_s": H3_LOAD_S,
        },
        "modelos": json.loads((WORK / "modelos.json").read_text("utf-8")),
        "corpus": json.loads((WORK / "corpus" / "PTNOVO-contagem.json").read_text("utf-8")),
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
