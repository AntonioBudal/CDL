"""EXP-052 — CER, WER, CER nas 20 linhas densas e nas 42 outras e parte de omissões por leitor e
recorte; conferência do A0; H1–H3 e a regra de decisão da spec. Sem numpy nem torch: lê as leituras
gravadas pelo ``read.py`` (fora do Git) e grava ``resultados.json`` só com números.

Uso: ``python decide.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-052")
_HERE = Path(__file__).resolve()
EXPERIMENTS = _HERE.parents[2]
OUT = _HERE.parents[1] / "resultados.json"

DROP, DENSE_DROP, OMISSIONS = 0.05, 0.10, 0.40
EXPECTED_A0 = {"C0": 0.6582, "R1": 0.5775}
CROPS = ("A0", "A1", "A2")


def _module(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, EXPERIMENTS / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def decide(runs: dict) -> dict:
    """Com o R1, A2 contra A0: H1 CER cai ≥ 5 pontos; H2 CER das densas cai ≥ 10 pontos; H3 parte de
    omissões abaixo de 40 %. Recorte da medida: A2 se H1; senão A1 se cair ≥ 5 pontos; senão A0."""
    a0, a1, a2 = runs["A0"], runs["A1"], runs["A2"]
    h1 = round(a0["cer"] - a2["cer"], 4) >= DROP
    h2 = round(a0["cer_densas"] - a2["cer_densas"], 4) >= DENSE_DROP
    h3 = round(a2["omissoes"], 4) < OMISSIONS
    crop = "A2" if h1 else "A1" if round(a0["cer"] - a1["cer"], 4) >= DROP else "A0"
    return {"H1": h1, "H2": h2, "H3": h3, "recorte": crop}


def measures(rows: list[dict], dense: set[str], dec) -> dict:
    def cer(part):
        chars = sum(len(r["ref"]) for r in part)
        return round(sum(dec.distance(r["ref"], r["hyp"]) for r in part) / max(1, chars), 4)

    words = sum(len(r["ref"].split()) for r in rows)
    word_edits = sum(word_distance(r["ref"].split(), r["hyp"].split()) for r in rows)
    ops = {"sub": 0, "del": 0, "ins": 0}
    for r in rows:
        for part in dec.attribute(r["ref"], r["hyp"]).values():
            for k, v in part.items():
                ops[k] += v
    errors = max(1, sum(ops.values()))
    return {
        "lines": len(rows),
        "cer": cer(rows),
        "wer": round(word_edits / max(1, words), 4),
        "cer_densas": cer([r for r in rows if r["id"] in dense]),
        "cer_outras": cer([r for r in rows if r["id"] not in dense]),
        "omissoes": round(ops["del"] / errors, 4),
        "trocas": round(ops["sub"] / errors, 4),
        "insercoes": round(ops["ins"] / errors, 4),
    }


def word_distance(ref: list[str], hyp: list[str]) -> int:
    """A mesma distância de palavras do ``evaluate.py`` do EXP-031P (copiada: aquele módulo importa
    torch)."""
    previous = list(range(len(hyp) + 1))
    for i, a in enumerate(ref, 1):
        current = [i]
        for j, b in enumerate(hyp, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (a != b)))
        previous = current
    return previous[-1]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    dec = _module("EXP-051-erro-por-tipo-de-palavra/harness/decompose.py", "exp051_decompose")
    dense_info = json.loads(
        (EXPERIMENTS / "EXP-051-erro-por-tipo-de-palavra/resultados.json").read_text("utf-8")
    )["observacao_densidade"]["autor"][0]
    dense = set(dense_info["ids"])
    readings = json.loads((WORK / "leituras.json").read_text(encoding="utf-8"))
    table = {
        cond: {crop: measures(readings[cond][crop], dense, dec) for crop in CROPS}
        for cond in ("C0", "R1")
    }
    for cond, expected in EXPECTED_A0.items():
        if table[cond]["A0"]["cer"] != expected:
            raise SystemExit(f"{cond}/A0: CER {table[cond]['A0']['cer']} difere de {expected}")
    verdict = decide(table["R1"])
    result = {
        "experimento": "EXP-052",
        "nota": "só números; sem texto nem imagem. A0 retângulo reto (EXP-031P), A1 retângulo "
        "com fora do polígono pintado do fundo, A2 polígono endireitado. Densas: as 20 linhas do "
        "EXP-051.",
        "regra": {"h1_queda": DROP, "h2_queda_densas": DENSE_DROP, "h3_omissoes_abaixo": OMISSIONS},
        "preparo": json.loads((WORK / "preparo.json").read_text(encoding="utf-8")),
        "medidas": table,
        "hipoteses": verdict,
    }
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(json.dumps({"medidas": table, "hipoteses": verdict}, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
