"""EXP-054 — medidas do R1 e do VLM em cada amostra (as do EXP-052: CER, WER, densas e outras no
autor, omissões), a conferência do R1 no autor (51,27 %), o custo do VLM, H1–H3 e a decisão. Lê as
leituras gravadas fora do Git e grava ``resultados.json`` só com números. Ambiente do subprojeto.

Uso: ``python decide.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
import unicodedata
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-054")
_HERE = Path(__file__).resolve()
EXPERIMENTS = _HERE.parents[2]
OUT = _HERE.parents[1] / "resultados.json"
SETS = ("autor", "bressay", "gnhk")

H1_GAIN, H3_SECONDS, H3_PEAK_GB = 0.10, 15.0, 5.0
EXPECTED_R1_AUTHOR = 0.5127


def _module(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, EXPERIMENTS / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def norm(text: str) -> str:
    """A normalização do ``evaluate.py`` do EXP-031P (copiada: aquele módulo importa torch)."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def decide(runs: dict, median_s: float, peak_gb: float) -> dict:
    """H1 VLM ≥ 10 pontos melhor que o R1 no autor; H2 VLM ≤ R1 no BRESSAY; H3 mediana ≤ 15 s por
    linha e pico ≤ 5 GB. Professor se H1 e H3; caro se só H1; sem professor se H1 falha."""
    r1, vlm = runs["R1"], runs["VLM"]
    h1 = round(r1["autor"]["cer"] - vlm["autor"]["cer"], 4) >= H1_GAIN
    h2 = round(vlm["bressay"]["cer"], 4) <= round(r1["bressay"]["cer"], 4)
    h3 = round(median_s, 4) <= H3_SECONDS and round(peak_gb, 4) <= H3_PEAK_GB
    outcome = ("professor" if h3 else "professor_caro") if h1 else "sem_professor"
    return {
        "H1": h1,
        "H2": h2,
        "H3": h3,
        "ganho_no_autor": round(r1["autor"]["cer"] - vlm["autor"]["cer"], 4),
        "decisao": outcome,
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    d052 = _module("EXP-052-recorte-das-linhas-do-autor/harness/decide.py", "exp052_decide")
    dec = _module("EXP-051-erro-por-tipo-de-palavra/harness/decompose.py", "exp051_decompose")
    dense = set(
        json.loads(
            (EXPERIMENTS / "EXP-051-erro-por-tipo-de-palavra/resultados.json").read_text("utf-8")
        )["observacao_densidade"]["autor"][0]["ids"]
    )
    r1 = json.loads((WORK / "leituras_r1.json").read_text("utf-8"))
    cache = json.loads((WORK / "vlm.json").read_text("utf-8"))
    cost = json.loads((WORK / "custo.json").read_text("utf-8"))
    runs: dict = {"R1": {}, "VLM": {}}
    empty = {}
    for name in SETS:
        items = json.loads((WORK / "medida" / f"{name}.json").read_text("utf-8"))
        vlm_rows = [
            {"id": i["id"], "ref": norm(i["text"]), "hyp": norm(cache[f"{name}:{i['id']}"]["hyp"])}
            for i in items
        ]
        empty[name] = sum(not r["hyp"] for r in vlm_rows)
        runs["R1"][name] = d052.measures(r1[name], dense, dec)
        runs["VLM"][name] = d052.measures(vlm_rows, dense, dec)
    if runs["R1"]["autor"]["cer"] != EXPECTED_R1_AUTHOR:
        raise SystemExit(
            f"R1 no autor: {runs['R1']['autor']['cer']} difere de {EXPECTED_R1_AUTHOR}"
        )
    verdict = decide(runs, cost["mediana_s"], cost["pico_gb"])
    result = {
        "experimento": "EXP-054",
        "nota": "só números; sem texto nem imagem. Autor: 62 linhas no recorte A2 (EXP-052); "
        "BRESSAY e GNHK: 300 linhas sorteadas da medida do EXP-031P (semente exp-054). Densas: "
        "as 20 linhas do EXP-051 (só no autor).",
        "regra": {"h1_ganho": H1_GAIN, "h3_mediana_s": H3_SECONDS, "h3_pico_gb": H3_PEAK_GB},
        "medidas": runs,
        "respostas_vazias_do_vlm": empty,
        "custo_vlm": cost,
        "hipoteses": verdict,
    }
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(json.dumps({"medidas": runs, "hipoteses": verdict}, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
