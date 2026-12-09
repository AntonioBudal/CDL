"""EXP-058 — escolha da grade, H1–H3 para os candidatos S e M, e a decisão. Só números na saída.

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-058")
EXP057_WORK = Path("D:/Leitorum-DI/trabalho/exp-057")
OUT = Path(__file__).resolve().parents[1] / "resultados.json"
H1_LOSS, H3_LOSS = 0.005, 0.010
CANDIDATES = ("S", "M")


def _params(key: str) -> tuple[float, float]:
    return float(key.split("a=")[1].split()[0]), float(key.split("b=")[1])


def choose(grid: dict, name: str, betas) -> dict:
    """Menor CER do modelo ``name``; empate fica com o menor α, depois o menor β."""
    keys = [k for k in grid if k.startswith(name + " ")]
    key = min(keys, key=lambda k: (grid[k]["cer"], *_params(k)))
    alpha, beta = _params(key)
    return {"alpha": alpha, "beta": beta, "cer": grid[key]["cer"], "borda": beta == max(betas)}


def decide(runs: dict) -> dict:
    """H1 BRESSAY ≤ P + 0,5 ponto; H2 GNHK ≤ G; H3 autor ≤ P + 1,0 ponto, para S e M."""
    p, g = runs["P"], runs["G"]
    out: dict = {}
    passing = []
    for name in CANDIDATES:
        x = runs[name]
        h = {
            "H1": round(x["bressay"]["cer"] - p["bressay"]["cer"], 4) <= H1_LOSS,
            "H2": round(x["gnhk"]["cer"] - g["gnhk"]["cer"], 4) <= 0,
            "H3": round(x["autor"]["cer"] - p["autor"]["cer"], 4) <= H3_LOSS,
        }
        out[name] = h
        if all(h.values()):
            passing.append(name)
    if passing:
        winner = min(passing, key=lambda n: (runs[n]["bressay"]["cer"] + runs[n]["gnhk"]["cer"], n))
        out["decisao"], out["candidato"] = "receita_unica", winner
    else:
        out["decisao"], out["candidato"] = "so_portugues", None
    return out


def _describe(test: dict, exp057: dict) -> dict:
    sets = ("bressay", "gnhk", "autor")
    return {
        "P_menos_L2_exp057": {
            s: round(test["P"][s]["cer"] - exp057["L2"][s]["cer"], 4) for s in sets
        },
        "E_menos_G_gnhk": round(test["E"]["gnhk"]["cer"] - test["G"]["gnhk"]["cer"], 4),
        "S_fracao_ingles": {s: test["S"][s].get("fracao_E") for s in sets},
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    test = json.loads((WORK / "teste-medidas.json").read_text("utf-8"))
    validation = json.loads((WORK / "validacao.json").read_text("utf-8"))
    exp057 = json.loads((EXP057_WORK / "teste-medidas.json").read_text("utf-8"))
    result = {
        "experimento": "EXP-058",
        "nota": (
            "só números; sem texto nem imagem. Validação: 500 linhas do BRESSAY val (sorteio do "
            "EXP-057). Teste: medidas do EXP-031P (BRESSAY 2.000, GNHK 1.918) e autor A2 (62)."
        ),
        "regra": {"h1_perda_max": H1_LOSS, "h2_perda_max": 0.0, "h3_perda_max": H3_LOSS},
        "modelos_de_lingua": {
            n: json.loads((WORK / "corpus" / f"{n}.lm.json").read_text("utf-8"))
            for n in ("EN", "M")
        },
        "validacao": validation,
        "teste": test,
        "descricao": _describe(test, exp057),
        "hipoteses": decide(test),
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps(result["hipoteses"], ensure_ascii=False))
    print(json.dumps(result["descricao"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
