"""Feature 140 do Leitorum: limiar de "Linhas para conferir" do B2, só na validação (BRESSAY val
500 e GNHK val 500), com as probabilidades já gravadas. Regra da spec 086: o maior valor, em
passos de 0,05, que marca no máximo 1 em cada 4 linhas nas duas. Ambiente do subprojeto; na
saída, só números.

Uso: ``python calibrar.py``
"""

from __future__ import annotations

import json
import sys

from base import MOTOR_ALPHA, MOTOR_BETA, VAL_SETS, WORK, write_json

MAX_FLAGGED = 0.25
STEPS = [round(0.5 + 0.05 * i, 2) for i in range(10)]


def confidence(frames: list) -> float:
    """Confiança do motor: média das probabilidades dos símbolos do caminho guloso."""
    kept, previous = [], 0
    for blank, tokens, probs in frames:
        token, p = 0, blank
        for candidate, value in zip(tokens, probs, strict=True):
            if value > p:
                token, p = candidate, value
        if token not in (0, previous):
            kept.append(p)
        previous = token
    return sum(kept) / len(kept) if kept else 0.0


def choose(flagged: dict[float, list[float]]) -> float | None:
    """Maior limiar cuja fração marcada cabe no máximo em todos os conjuntos."""
    fits = [step for step, fractions in flagged.items() if max(fractions) <= MAX_FLAGGED]
    return max(fits, default=None)


def main() -> int:
    from decodificar import Decoder, rows_of

    sys.stdout.reconfigure(encoding="utf-8")
    dec = Decoder()
    models = dec.models(1)
    table: dict = {}
    for name in VAL_SETS:
        rows = rows_of("B2-s1234-p2", name)
        reads, _ = dec.decode(rows, models, MOTOR_ALPHA, MOTOR_BETA)
        values = [confidence(row["frames"]) for row in rows]
        table[name] = {}
        for step in STEPS:
            low = [r for r, v in zip(reads, values, strict=True) if v < step]
            high = [r for r, v in zip(reads, values, strict=True) if v >= step]
            table[name][step] = {
                "marcadas": round(len(low) / len(rows), 4),
                "cer_marcadas": round(dec.cer(low), 4) if low else None,
                "cer_demais": round(dec.cer(high), 4) if high else None,
            }
            print(name, step, json.dumps(table[name][step]), flush=True)
    limit = choose({s: [table[n][s]["marcadas"] for n in VAL_SETS] for s in STEPS})
    write_json(WORK / "limiar.json", {"limiar": limit, "tabela": table})
    print("limiar", limit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
