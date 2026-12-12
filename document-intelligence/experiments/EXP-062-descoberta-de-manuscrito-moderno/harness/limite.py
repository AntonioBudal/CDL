"""EXP-062 — limite de impresso: percentil 99 da confiança gulosa do leitor do site nas linhas
manuscritas da BRESSAY val e da GNHK val (probabilidades podadas do EXP-059, as mesmas do manifesto
``splits/validacao-v1.json``). Acima dele, a linha é tratada como provavelmente impressa.

A confiança é a do motor: a média das probabilidades dos símbolos mantidos no guloso. A poda guarda
o branco e as letras mais prováveis de cada coluna, então o argmax e a sua probabilidade são exatos.

Uso: ``python limite.py``
"""

from __future__ import annotations

import importlib.util
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROBS = Path("D:/Leitorum-DI/trabalho/exp-059/probs")
WORK = Path("D:/Leitorum-DI/trabalho/exp-062")
SETS = ("validacao", "validacao_gnhk")
Q = 0.99


def _regras():
    spec = importlib.util.spec_from_file_location("e062_regras", HERE / "regras.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def greedy_confidence(frames: list) -> float:
    """``frames``: colunas ``[branco, [índices], [probs]]`` (letras em ordem decrescente)."""
    kept, previous = [], None
    for blank, indices, probs in frames:
        if indices and probs[0] > blank:
            token, prob = indices[0], probs[0]
        else:
            token, prob = 0, blank
        if token != previous and token != 0:
            kept.append(prob)
        previous = token
    return statistics.fmean(kept) if kept else 0.0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    regras = _regras()
    values = {}
    for name in SETS:
        rows = json.loads((PROBS / f"{name}.json").read_text("utf-8"))
        values[name] = [greedy_confidence(row["frames"]) for row in rows]
    everything = [v for vs in values.values() for v in vs]
    result = {
        "q": Q,
        "limite": round(regras.percentile(everything, Q), 4),
        "linhas": len(everything),
        "por_conjunto": {n: round(regras.percentile(v, Q), 4) for n, v in values.items()},
        "mediana": round(statistics.median(everything), 4),
    }
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "limite.json").write_text(json.dumps(result, indent=1), "utf-8")
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
