"""EXP-055 — portões do piloto (P1–P3 e N) e decisão (H1–H3, regra da semente). Grava
``resultados.json`` só com números.

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-055")
OUT = Path(__file__).resolve().parents[1] / "resultados.json"

PEAK_GB, HOURS, PILOT_CER, FAIL_RATE = 5.0, 30.0, 0.50, 0.20
H1_GAIN, H2_BRESSAY, H2_GNHK, H3_ACCENTS, NEAR = 0.02, 0.270, 0.151, 0.50, 0.01
REFERENCE = {
    "C0": {"bressay": 0.299, "acentos": 0.76, "gnhk": 0.151, "autor_a2": 0.5893},
    "R1": {"bressay": 0.232, "acentos": 0.326, "gnhk": 0.145, "autor_a2": 0.5127},
}


def gates(peak_gb: float, median_s: float, cer_c0: float, fail_rate: float) -> dict:
    """P1 pico ≤ 5 GB; P2 mediana × N ≤ 30 h, com N = 6.000 ou, se não couber, 3.000; P3 CER do C0
    ≤ 50 % e falha (CER > 80 %) ≤ 20 %. N é ``None`` se algum portão falhar."""
    p1 = round(peak_gb, 4) <= PEAK_GB
    budget = HOURS * 3600
    n = next((k for k in (6000, 3000) if round(median_s * k, 6) <= budget), None)
    p2 = n is not None
    p3 = round(cer_c0, 4) <= PILOT_CER and round(fail_rate, 4) <= FAIL_RATE
    return {"P1": p1, "P2": p2, "P3": p3, "N": n if (p1 and p2 and p3) else None}


def decide(runs: dict) -> dict:
    """H1 E1 ≥ 2 pontos melhor que F1 no BRESSAY; H2 E1 ≤ 27,0 % no BRESSAY e ≤ 15,1 % no GNHK;
    H3 acentos do E1 ≤ 50 %. Repetir com outra semente se H1 ou H2 ficar a < 1 ponto do limite."""
    e, f = runs["E1"], runs["F1"]
    gain = round(f["bressay"] - e["bressay"], 4)
    h1 = gain >= H1_GAIN
    h2 = round(e["bressay"], 4) <= H2_BRESSAY and round(e["gnhk"], 4) <= H2_GNHK
    h3 = round(e["acentos"], 4) <= H3_ACCENTS
    margins = (
        abs(gain - H1_GAIN),
        abs(round(e["bressay"], 4) - H2_BRESSAY),
        abs(round(e["gnhk"], 4) - H2_GNHK),
    )
    repeat = any(round(m, 4) < NEAR for m in margins)
    outcome = "fonte" if h1 and h2 else ("sintetico" if h2 else "fecha")
    return {
        "H1": h1,
        "H2": h2,
        "H3": h3,
        "ganho_sobre_F1": gain,
        "repetir": repeat,
        "decisao": outcome,
    }


def _summary(result: dict) -> dict:
    return {
        "bressay": result["bressay"]["cer"],
        "wer": result["bressay"]["wer"],
        "acentos": result["bressay"]["accent_error"],
        "gnhk": result["gnhk"]["cer"],
    }


def pilot_only() -> dict:
    """Portão do piloto reprovado: o resultado tem só o piloto, a comparação com e sem cache e o
    diagnóstico das falhas (por parada, tamanho do estilo e acento), sem textos."""
    import statistics

    pilot = json.loads((WORK / "piloto.json").read_text("utf-8"))
    log = json.loads((WORK / "geracao.json").read_text("utf-8"))
    frases = {f["id"]: f for f in json.loads((WORK / "frases.json").read_text("utf-8"))}
    styles = {s["id"]: s for s in json.loads((WORK / "estilos.json").read_text("utf-8"))}
    from PIL import Image

    groups: dict[str, list[float]] = {}
    style_px: dict[str, list[int]] = {}
    for sid, cer in pilot.pop("cer_por_linha").items():
        f = frases[sid]
        with Image.open(styles[f["style"]]["image"]) as image:
            width = image.width
        stopped = log[sid]["w"] < 2030
        accent = any(c in "áàâãéêíóôõúç" for c in f["text"].lower())
        for key in ("parou" if stopped else "nao_parou", "com_acento" if accent else "sem_acento"):
            groups.setdefault(key, []).append(cer)
            style_px.setdefault(key, []).append(width)
    diagnosis = {
        key: {
            "linhas": len(values),
            "cer_mediano": round(statistics.median(values), 4),
            "falhas": sum(v > 0.80 for v in values),
            "estilo_px_mediano": statistics.median(style_px[key]),
        }
        for key, values in sorted(groups.items())
    }
    check = json.loads((WORK / "fast-check.json").read_text("utf-8"))
    return {"piloto": pilot, "diagnostico": diagnosis, "cache_contra_original": check}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if json.loads((WORK / "piloto.json").read_text("utf-8"))["portoes"]["N"] is None:
        result = pilot_only()
        OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False), "utf-8")
        print(json.dumps(result, indent=1))
        return 0
    measured = json.loads((WORK / "resultados.json").read_text("utf-8"))
    author = json.loads((WORK / "autor-a2.json").read_text("utf-8"))
    runs = {}
    for cond in ("E1", "F1"):
        seeds = [k for k in measured if k == cond or k.startswith(f"{cond}-s")]
        rows = [_summary(measured[k]) for k in seeds]
        mean = {key: round(sum(r[key] for r in rows) / len(rows), 4) for key in rows[0]}
        mean["autor_a2"] = round(sum(author[k]["cer"] for k in seeds) / len(seeds), 4)
        mean["sementes"] = seeds
        runs[cond] = mean
    result = {
        "referencia": REFERENCE,
        "condicoes": runs,
        "por_semente": {k: _summary(v) for k, v in measured.items()},
        "autor_por_semente": author,
        "decisao": decide(runs),
    }
    for name in ("piloto.json", "render.json", "geracao-resumo.json"):
        path = WORK / name
        if path.is_file():
            result[name.removesuffix(".json")] = json.loads(path.read_text("utf-8"))
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps(result["condicoes"], indent=1))
    print(json.dumps(result["decisao"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
