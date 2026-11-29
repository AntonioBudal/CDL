"""EXP-048 — média das duas sementes por condição, diferença entre sementes, H1–H4 e a regra de
decisão da spec. Sem o catálogo e sem torch: lê os registros de avaliação e grava
``resultados.json`` (só números).

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-048")
_HERE = Path(__file__).resolve()
EXP045 = _HERE.parents[2] / "EXP-045-bfl-sem-perder-o-ingles/resultados.json"
OUT = _HERE.parents[1] / "resultados.json"

BRESSAY_MAX, GNHK_MAX = 0.269, 0.171
ACCENT_GAIN, AUTHOR_GAIN, BRESSAY_COST = 0.03, 0.02, 0.01
SETS = ("bressay", "gnhk", "autor")
FIELDS = ("cer", "wer", "accent_error")


def summarize(first: dict, second: dict) -> dict:
    """Média das duas sementes e diferença absoluta de CER entre elas, por conjunto."""
    mean = {
        s: {
            f: None if first[s][f] is None else round((first[s][f] + second[s][f]) / 2, 4)
            for f in FIELDS
        }
        for s in SETS
    }
    spread = {s: round(abs(first[s]["cer"] - second[s]["cer"]), 4) for s in SETS}
    return {"media": mean, "diferenca_entre_sementes": spread}


def decide(g1: dict, r1: dict) -> dict:
    """H1–H4 sobre as médias; adota 2,5e-5 só com H1, H4 e (H2 ou H3)."""
    out = {
        "H1": r1["bressay"]["cer"] <= BRESSAY_MAX and r1["gnhk"]["cer"] <= GNHK_MAX,
        "H2": round(r1["bressay"]["accent_error"] - g1["bressay"]["accent_error"], 4)
        <= -ACCENT_GAIN,
        "H3": round(r1["autor"]["cer"] - g1["autor"]["cer"], 4) <= -AUTHOR_GAIN,
        "H4": round(r1["bressay"]["cer"] - g1["bressay"]["cer"], 4) <= BRESSAY_COST,
    }
    adopt = out["H1"] and out["H4"] and (out["H2"] or out["H3"])
    out["decisao"] = "adotar 2,5e-5" if adopt else "manter 5e-5"
    return out


def evaluation(condition: str) -> dict:
    log = WORK / f"avaliacao-{condition}.log"
    for line in log.read_text(encoding="utf-8").splitlines():
        if line.startswith(condition + " {"):
            return json.loads(line[len(condition) + 1 :])
    raise SystemExit(f"sem resultado em {log}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    r045 = json.loads(EXP045.read_text(encoding="utf-8"))
    runs = {
        "G1": r045["condicoes"]["G1"]["medidas"],
        **{c: evaluation(c) for c in ("G1-s4321", "R1", "R1-s4321")},
    }
    g1 = summarize(runs["G1"], runs["G1-s4321"])
    r1 = summarize(runs["R1"], runs["R1-s4321"])
    verdict = decide(g1["media"], r1["media"])
    prepared = json.loads((WORK / "preparo.json").read_text(encoding="utf-8"))
    result = {
        "experimento": "EXP-048",
        "nota": "só medidas; sem texto. autor = 62 linhas, imagens de 512 px. Medidas iguais às do "
        "EXP-031P ao EXP-047. G1 semente 1234 copiado do EXP-045.",
        "medida": r045["medida"],
        "regra": {
            "bressay_max": BRESSAY_MAX,
            "gnhk_max": GNHK_MAX,
            "h2_ganho_acentos": ACCENT_GAIN,
            "h3_ganho_autor": AUTHOR_GAIN,
            "h4_custo_bressay": BRESSAY_COST,
        },
        "referencias": {"C0": r045["referencias"]["C0"]},
        "lista": {"origem": r045["ciclos"]["G1"], "partes": r045["condicoes"]["G1"]["partes"]},
        "ciclos": {"G1": r045["ciclos"]["G1"], **prepared["runs"]},
        "execucoes": {
            "G1": {"taxa": "5e-5", "semente": 1234, "medidas": runs["G1"]},
            "G1-s4321": {"taxa": "5e-5", "semente": 4321, "medidas": runs["G1-s4321"]},
            "R1": {"taxa": "2.5e-5", "semente": 1234, "medidas": runs["R1"]},
            "R1-s4321": {"taxa": "2.5e-5", "semente": 4321, "medidas": runs["R1-s4321"]},
        },
        "condicoes": {"G1": g1, "R1": r1},
        "hipoteses": verdict,
    }
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(json.dumps({"G1": g1, "R1": r1, "hipoteses": verdict}, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
