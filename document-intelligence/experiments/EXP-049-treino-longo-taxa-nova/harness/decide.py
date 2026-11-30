"""EXP-049 — conferência do passo 392 contra o R1, médias das duas sementes por duração, H1–H3 e a
regra de decisão da spec. Sem o catálogo e sem torch: lê os registros de avaliação e grava
``resultados.json`` (só números).

Uso: ``python decide.py --conferir`` (só a conferência) | ``python decide.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-049")
MODELS = Path("D:/Leitorum-DI/modelos/exp-049")
_HERE = Path(__file__).resolve()
EXP048 = _HERE.parents[2] / "EXP-048-g1-taxa-menor"
OUT = _HERE.parents[1] / "resultados.json"

_spec = importlib.util.spec_from_file_location("exp048_decide", EXP048 / "harness/decide.py")
decide048 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(decide048)
summarize = decide048.summarize

BRESSAY_MAX, GNHK_MAX = 0.269, 0.171
CHECK_TOLERANCE = 0.003
BRESSAY_GAIN, AUTHOR_GAIN = 0.01, 0.02
LENGTHS = (784, 1176, 1568)
SEEDS = (1234, 4321)


def check(snapshot: dict, r1: dict) -> bool:
    """A cópia do passo 392 repete o R1 da mesma semente a menos de 0,3 ponto no BRESSAY."""
    return abs(snapshot["bressay"]["cer"] - r1["bressay"]["cer"]) <= CHECK_TOLERANCE


def passes(m: dict) -> bool:
    return m["bressay"]["cer"] <= BRESSAY_MAX and m["gnhk"]["cer"] <= GNHK_MAX


def decide(r1: dict, lengths: dict[int, dict]) -> dict:
    """H1: menor duração que passa na regra com BRESSAY ≤ R1 − 1 ponto. H2: GNHK no passo 1568.
    H3: autor da duração escolhida ≤ R1 − 2 pontos."""
    chosen = None
    for steps in sorted(lengths):
        m = lengths[steps]
        gain = round(m["bressay"]["cer"] - r1["bressay"]["cer"], 4)
        if passes(m) and gain <= -BRESSAY_GAIN:
            chosen = steps
            break
    author = (
        chosen is not None
        and round(lengths[chosen]["autor"]["cer"] - r1["autor"]["cer"], 4) <= -AUTHOR_GAIN
    )
    return {
        "H1": chosen is not None,
        "H2": lengths[max(lengths)]["gnhk"]["cer"] <= GNHK_MAX,
        "H3": bool(author),
        "escolhida": chosen,
        "decisao": f"{chosen} passos" if chosen else "manter 392 passos",
    }


def evaluation(condition: str) -> dict:
    log = WORK / f"avaliacao-{condition}.log"
    for line in log.read_text(encoding="utf-8").splitlines():
        if line.startswith(condition + " {"):
            return json.loads(line[len(condition) + 1 :])
    raise SystemExit(f"sem resultado em {log}")


def stretch_losses(log: list[dict], every: int = 392) -> dict[int, float]:
    """Média dos registros de perda em cada trecho (k − every, k]; o registro sai a cada 25 passos
    e cada ponto isolado oscila muito."""
    out = {}
    for end in range(every, max(e["step"] for e in log) + every, every):
        part = [e["loss"] for e in log if end - every < e["step"] <= end]
        if part:
            out[end] = round(sum(part) / len(part), 4)
    return out


def losses(cond: str) -> dict[int, float]:
    return stretch_losses(json.loads((MODELS / f"{cond}.json").read_text(encoding="utf-8"))["log"])


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    r048 = json.loads((EXP048 / "resultados.json").read_text(encoding="utf-8"))
    runs048 = r048["execucoes"]
    r1_runs = {1234: runs048["R1"]["medidas"], 4321: runs048["R1-s4321"]["medidas"]}
    snapshot = evaluation("T-s1234-392")
    ok = check(snapshot, r1_runs[1234])
    print(
        f"conferência: passo 392 {snapshot['bressay']['cer']:.4f} contra R1 "
        f"{r1_runs[1234]['bressay']['cer']:.4f} → {'ok' if ok else 'FALHOU'}"
    )
    if "--conferir" in argv:
        return 0 if ok else 1
    runs = {(s, k): evaluation(f"T-s{s}-{k}") for s in SEEDS for k in LENGTHS}
    r1 = summarize(r1_runs[1234], r1_runs[4321])
    conds = {k: summarize(runs[(1234, k)], runs[(4321, k)]) for k in LENGTHS}
    verdict = decide(r1["media"], {k: v["media"] for k, v in conds.items()})
    prepared = json.loads((WORK / "preparo.json").read_text(encoding="utf-8"))
    result = {
        "experimento": "EXP-049",
        "nota": "só medidas; sem texto. autor = 62 linhas, imagens de 512 px. Medidas iguais às do "
        "EXP-031P ao EXP-048. R1 copiado do EXP-048.",
        "medida": r048["medida"],
        "regra": {
            "bressay_max": BRESSAY_MAX,
            "gnhk_max": GNHK_MAX,
            "h1_ganho_bressay": BRESSAY_GAIN,
            "h3_ganho_autor": AUTHOR_GAIN,
            "conferencia_tolerancia": CHECK_TOLERANCE,
        },
        "lista": r048["lista"],
        "taxa": "2.5e-5",
        "ciclos": prepared["runs"],
        "conferencia": {"passo_392": snapshot, "R1": r1_runs[1234], "ok": ok},
        "perda_de_treino": {f"T-s{s}": losses(f"T-s{s}") for s in SEEDS},
        "execucoes": {f"T-s{s}-{k}": runs[(s, k)] for s in SEEDS for k in LENGTHS},
        "condicoes": {"R1 (392)": r1, **{f"T{k // 392} ({k})": v for k, v in conds.items()}},
        "hipoteses": verdict,
    }
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(json.dumps({"condicoes": result["condicoes"], "hipoteses": verdict}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
