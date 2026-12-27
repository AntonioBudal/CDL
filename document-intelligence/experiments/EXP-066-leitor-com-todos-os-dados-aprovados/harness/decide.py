"""EXP-066 — H1–H4, o portão A, o candidato e ``resultados.json`` (só números e ids curtos).

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import statistics
import sys

from base import HERE, SEEDS, TEST_SETS, TRABALHO, WORK, read_json, write_json

SITE_GNHK = 0.1247  # o Dp do EXP-059, o leitor do site hoje
GAIN, SLACK, SLACK_EN = 0.010, 0.005, 0.003
GATE = 0.050
MEMORY_LIMIT_MB, PAGE_LIMIT_S, PAGE_LINES = 300.0, 2.0, 30


def mean_of(measures: dict, label: str, name: str, field: str = "cer", seeds=SEEDS) -> float:
    return round(statistics.fmean(measures[f"{s}/{label}"][name][field] for s in seeds), 4)


def _guards(m: dict, b1: dict) -> bool:
    """As guardas do portão A, iguais às de H2."""
    return (
        m["gnhk"] <= SITE_GNHK
        and round(m["autor"] - b1["autor"], 4) <= SLACK
        and round(m["ldod"] - b1["ldod"], 4) <= SLACK
    )


def hypotheses(measures: dict, b1: dict, b1_seeds: dict, memory_mb: float) -> dict:
    d = {n: mean_of(measures, "d", n) for n in TEST_SETS}
    var = {n: mean_of(measures, "L", n) for n in TEST_SETS}
    h1 = round(d["bressay"] - b1["bressay"], 4) <= -GAIN
    h2 = _guards(d, b1)
    h3 = all(round(measures[f"{s}/d"]["bressay"]["cer"] - b1["bressay"], 4) <= -GAIN for s in SEEDS)
    page_s = PAGE_LINES * max(mean_of(measures, "L", n, "s_media") for n in TEST_SETS)
    h4 = (
        round(var["bressay"] - d["bressay"], 4) <= -GAIN
        and round(var["gnhk"] - d["gnhk"], 4) <= SLACK_EN
        and round(var["autor"] - d["autor"], 4) <= SLACK
        and round(var["ldod"] - d["ldod"], 4) <= SLACK
        and memory_mb <= MEMORY_LIMIT_MB
        and round(page_s, 4) <= PAGE_LIMIT_S
    )
    gate = None
    if d["bressay"] <= GATE and h2:
        gate = "d"
    elif h4 and var["bressay"] <= GATE and _guards(var, b1):
        gate = "L"
    return {
        "H1": h1,
        "H2": h2,
        "H3": h3,
        "H4": h4,
        "portao_A": gate is not None,
        "portao_A_com": gate,
        "candidato": "B2" if h1 and h2 and h3 else "B1",
        "medias": {"B1d": b1, "B2d": d, "B2L": var},
        "B1d_bressay_por_semente": b1_seeds,
        "s_por_pagina_L": round(page_s, 2),
        "memoria_L_mb": memory_mb,
    }


def only_numbers(obj, path: str = "") -> list[str]:
    """Os caminhos com texto que não é um id curto (sem espaço, até 64 caracteres)."""
    bad = []
    if isinstance(obj, dict):
        for name, value in obj.items():
            if " " in str(name) and not str(name).startswith(("B2 B2-s", "L B2-s")):
                bad.append(f"{path}/{name}")
            bad.extend(only_numbers(value, f"{path}/{name}"))
    elif isinstance(obj, list):
        for n, value in enumerate(obj):
            bad.extend(only_numbers(value, f"{path}/{n}"))
    elif isinstance(obj, str) and (" " in obj or len(obj) > 64):
        bad.append(path)
    return bad


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    old = read_json(TRABALHO / "exp-064" / "teste-medidas.json")
    old_seeds = ("B1", "B1-s4321")
    b1 = {n: mean_of(old, "d", n, seeds=old_seeds) for n in TEST_SETS}
    result = {
        "experimento": "EXP-066",
        "preparo": read_json(WORK / "preparo.json"),
        "passadas": read_json(WORK / "passadas.json"),
        "escolha_passada": read_json(WORK / "escolha-passada.json"),
        "validacao": read_json(WORK / "validacao.json"),
        "medidas": (measures := read_json(WORK / "teste-medidas.json")),
        "analise": read_json(WORK / "analise.json"),
        "hipoteses": hypotheses(
            measures,
            b1,
            {s: old[f"{s}/d"]["bressay"]["cer"] for s in old_seeds},
            read_json(WORK / "memoria.json")["L"]["mb_a_mais"],
        ),
    }
    bad = only_numbers(result)
    if bad:
        raise SystemExit(f"texto na saída: {bad[:5]}")
    write_json(HERE.parent / "resultados.json", result)
    print(json.dumps(result["hipoteses"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
