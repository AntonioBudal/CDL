"""EXP-065 — H1–H4 e ``resultados.json`` (só números e ids curtos).

Uso: ``python decide.py``
"""

from __future__ import annotations

import json
import statistics
import sys

from comum import (
    HERE,
    MEMORY_LIMIT_MB,
    PAGE_LIMIT_S,
    PAGE_LINES,
    SEEDS,
    TEST_SETS,
    WORK,
    read_json,
    write_json,
)

GAIN, SLACK, SLACK_EN = 0.010, 0.005, 0.003


def mean_of(measures: dict, label: str, name: str, field: str = "cer") -> float:
    return round(statistics.fmean(measures[f"{s}/{label}"][name][field] for s in SEEDS), 4)


def hypotheses(measures: dict, memory_mb: float | None) -> dict:
    """D* e K* no teste; sem K* válida, as quatro ficam refutadas."""
    if "B1/K*" not in measures:
        return {"H1": False, "H2": False, "H3": False, "H4": False, "sem_K": True}
    d = {n: mean_of(measures, "D*", n) for n in TEST_SETS}
    k = {n: mean_of(measures, "K*", n) for n in TEST_SETS}
    h1 = round(k["bressay"] - d["bressay"], 4) <= -GAIN
    h2 = (
        round(k["autor"] - d["autor"], 4) <= SLACK
        and round(k["ldod"] - d["ldod"], 4) <= SLACK
        and round(k["gnhk"] - d["gnhk"], 4) <= SLACK_EN
    )
    h3 = all(
        round(measures[f"{s}/K*"]["bressay"]["cer"] - measures[f"{s}/D*"]["bressay"]["cer"], 4)
        <= -GAIN
        for s in SEEDS
    )
    page_s = PAGE_LINES * max(mean_of(measures, "K*", n, "s_media") for n in TEST_SETS)
    h4 = memory_mb is not None and memory_mb <= MEMORY_LIMIT_MB and page_s <= PAGE_LIMIT_S
    return {
        "H1": h1,
        "H2": h2,
        "H3": h3,
        "H4": h4,
        "medias": {"D*": d, "K*": k},
        "s_por_pagina": round(page_s, 2),
        "memoria_mb": memory_mb,
    }


def only_numbers(obj, path: str = "") -> list[str]:
    """Os caminhos com texto que não é um id curto (sem espaço, até 40 caracteres)."""
    bad = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            if " " in str(key) and not str(key).startswith(("D k=", "K1 k=", "K2 k=")):
                bad.append(f"{path}/{key}")
            bad.extend(only_numbers(value, f"{path}/{key}"))
    elif isinstance(obj, list):
        for n, value in enumerate(obj):
            bad.extend(only_numbers(value, f"{path}/{n}"))
    elif isinstance(obj, str) and (" " in obj or len(obj) > 40):
        bad.append(path)
    return bad


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    validation = read_json(WORK / "validacao.json")
    measures = read_json(WORK / "teste-medidas.json")
    memory = read_json(WORK / "memoria.json")
    star = validation["K*"]
    memory_mb = None
    if star:
        memory_mb = memory[f"{star} k={validation['escolha'][star]['k']}"]["mb_a_mais"]
    result = {
        "experimento": "EXP-065",
        "escolha": validation["escolha"],
        "K*": star,
        "memoria": memory,
        "modelos": read_json(WORK / "modelos.json"),
        "conjuntos": read_json(WORK / "conjuntos.json"),
        "medidas": measures,
        "analise": read_json(WORK / "analise.json"),
        "hipoteses": hypotheses(measures, memory_mb),
    }
    bad = only_numbers(result)
    if bad:
        raise SystemExit(f"texto na saída: {bad[:5]}")
    write_json(HERE.parent / "resultados.json", result)
    print(json.dumps(result["hipoteses"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
