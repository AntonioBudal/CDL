"""EXP-063 — hipóteses e decisão (só números). Lê ``medidas.json`` e, se houver, o registro da
sessão cronometrada do usuário no protótipo (``fila-ldod.registro.jsonl``), e grava
``resultados.json``.

Uso: ``uv run python decide.py``
"""

from __future__ import annotations

import importlib.util
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path("D:/Leitorum-DI/trabalho/exp-063")
OUT = HERE.parent / "resultados.json"
GATE_PER_HOUR = 300.0
H2_GAIN = 0.10
H3_TOLERANCE = 0.30
H3_MIN_LINES = 30


def _tempo():
    spec = importlib.util.spec_from_file_location("e063_tempo", HERE / "tempo.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def h1(measures: dict) -> dict:
    best = max(measures, key=lambda p: measures[p]["ldod"]["por_hora_metade"])
    pace = measures[best]["ldod"]["por_hora_metade"]
    return {"melhor": best, "por_hora_metade": pace, "confirmada": pace >= GATE_PER_HOUR}


def h2(measures: dict) -> dict:
    out = {}
    for name in ("ldod", "validacao"):
        p0, p1 = measures["P0"][name], measures["P1"][name]
        out[name] = {
            "ganho": round(p1["por_hora"] / p0["por_hora"] - 1, 4) if p0["por_hora"] else 0.0,
            "acentos_p0": p0["acentos"],
            "acentos_p1": p1["acentos"],
        }
    ok = all(v["ganho"] >= H2_GAIN and v["acentos_p1"] <= v["acentos_p0"] for v in out.values())
    return {"por_conjunto": out, "confirmada": ok}


def h3(records: list[dict], model_seconds: dict) -> dict:
    """``records``: registro do protótipo; ``model_seconds``: segundos do modelo por item."""
    done = [r for r in records if r["item"] in model_seconds]
    if len(done) < H3_MIN_LINES:
        return {"linhas": len(done), "situacao": "nao_medida"}
    measured = statistics.fmean(r["segundos"] for r in done)
    model = statistics.fmean(model_seconds[r["item"]] for r in done)
    ratio = measured / model
    return {
        "linhas": len(done),
        "segundos_medidos": round(measured, 2),
        "segundos_modelo": round(model, 2),
        "razao": round(ratio, 3),
        "situacao": "confirmada" if abs(ratio - 1) <= H3_TOLERANCE else "refutada",
    }


def decide(r1: dict) -> str:
    return "propor_exp064_com_fonte" if r1["confirmada"] else "rotulador_fica_no_prototipo"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    tempo = _tempo()
    measures = json.loads((WORK / "medidas.json").read_text("utf-8"))
    log = WORK / "fila-ldod.registro.jsonl"
    records = (
        [json.loads(x) for x in log.read_text("utf-8").splitlines() if x] if log.is_file() else []
    )
    queue = WORK / "fila-ldod.json"
    pre = json.loads(queue.read_text("utf-8"))[0]["pre_rotulador"] if queue.is_file() else "P1"
    drafts = json.loads((WORK / f"rascunhos-{pre}.json").read_text("utf-8"))["ldod"]
    model = {x["id"]: tempo.line_seconds(x["ref"], x["hyp"]) for x in drafts}
    r1 = h1(measures)
    result = {
        "experimento": "EXP-063",
        "nota": "só números; rascunhos e transcrições ficam no D:",
        "regra": {"por_hora": GATE_PER_HOUR, "h2_ganho": H2_GAIN, "h3_tolerancia": H3_TOLERANCE},
        "medidas": measures,
        "hipoteses": {"H1": r1, "H2": h2(measures), "H3": h3(records, model)},
        "decisao": decide(r1),
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps({k: result["hipoteses"][k] for k in ("H1", "H3")}), result["decisao"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
