"""EXP-056 — roda os passos do EXP-055 sem alterá-los, com os caminhos do EXP-056.

* ``c0 [--pilot]`` (ambiente ``ft``): o ``c0_read`` do EXP-055. A frase que não parou em nenhuma
  tentativa não tem imagem e conta como CER 1 (falha). No piloto, acrescenta ao ``piloto.json`` a
  descrição com e sem acento e das tentativas.
* ``render`` (subprojeto): o ``render`` do EXP-055 (E1/F1 com a mesma degradação), com os ids
  ``exp056-…``.
* ``run …`` (``ft``): o ``run`` do EXP-055 (treino, medida, autor A2), com ``modelos/exp-056``.
* ``decide`` (subprojeto): o ``decide`` do EXP-055; se o piloto reprovar, só o piloto.

Uso: ``python steps.py c0 --pilot``, ``python steps.py render``,
``python steps.py run train --cond E1 --lr 2.5e-5``, ``python steps.py decide``
"""

from __future__ import annotations

import importlib.util
import json
import statistics
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-056")
MODELS = Path("D:/Leitorum-DI/modelos/exp-056")
ROOT = Path(__file__).resolve().parents[1]
EXP055 = ROOT.parent / "EXP-055-linhas-geradas-pelo-emuru" / "harness"
FAIL_CER = 0.80


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp055_{name}", EXP055 / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.WORK = WORK
    if hasattr(module, "MODELS"):
        module.MODELS = MODELS
    return module


def describe_pilot(pilot: dict, frases: list[dict], log: dict) -> dict:
    """CER mediano e falhas por grupo (com/sem acento, parou na 1ª, com nova tentativa, nunca
    parou) e a contagem das tentativas. Só números."""
    groups: dict[str, list[float]] = {}
    for f in frases:
        if not f["pilot"]:
            continue
        cer = pilot["cer_por_linha"][f["id"]]
        entry = log[f["id"]]
        keys = ["com_acento" if f["acento"] else "sem_acento"]
        if not entry["parou"]:
            keys.append("nunca_parou")
        elif entry["tentativas"] == 1:
            keys.append("parou_na_1a")
        else:
            keys.append("parou_com_nova_tentativa")
        for key in keys:
            groups.setdefault(key, []).append(cer)
    out = {
        key: {
            "linhas": len(values),
            "cer_mediano": round(statistics.median(values), 4),
            "falhas": sum(v > FAIL_CER for v in values),
        }
        for key, values in sorted(groups.items())
    }
    pilot_log = [log[f["id"]] for f in frases if f["pilot"]]
    out["tentativas"] = {
        str(k): sum(e["tentativas"] == k and e["parou"] for e in pilot_log) for k in (1, 2, 3)
    }
    out["tentativas"]["nenhuma"] = sum(not e["parou"] for e in pilot_log)
    out["tentativas_sem_parar"] = sum(e["tentativas"] - (1 if e["parou"] else 0) for e in pilot_log)
    return out


def c0(argv: list[str]) -> int:
    code = _load("c0_read").main(argv)
    if "--pilot" in argv:
        path = WORK / "piloto.json"
        pilot = json.loads(path.read_text("utf-8"))
        frases = json.loads((WORK / "frases.json").read_text("utf-8"))
        log = json.loads((WORK / "geracao.json").read_text("utf-8"))
        pilot["descricao"] = describe_pilot(pilot, frases, log)
        path.write_text(json.dumps(pilot, indent=1), "utf-8")
        print(json.dumps(pilot["descricao"], indent=1))
    return code


def render() -> int:
    code = _load("render").main()
    for cond in ("E1", "F1"):
        path = WORK / f"linhas-{cond}.json"
        items = json.loads(path.read_text("utf-8"))
        for item in items:
            item["id"] = item["id"].replace("exp055-", "exp056-", 1)
        path.write_text(json.dumps(items, ensure_ascii=False), "utf-8")
    return code


def decide() -> int:
    dec = _load("decide")
    dec.OUT = ROOT / "resultados.json"
    pilot = json.loads((WORK / "piloto.json").read_text("utf-8"))
    if pilot["portoes"]["N"] is not None:
        return dec.main()
    pilot.pop("cer_por_linha")
    result = {
        "piloto": pilot,
        "geracao": json.loads((WORK / "geracao-resumo.json").read_text("utf-8")),
    }
    dec.OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps(result, indent=1))
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    sys.stdout.reconfigure(encoding="utf-8")
    command, rest = argv[0], argv[1:]
    if command == "c0":
        return c0(rest)
    if command == "render":
        return render()
    if command == "run":
        run = _load("run")
        return run.main(rest)
    if command == "decide":
        return decide()
    raise SystemExit(f"comando desconhecido: {command}")


if __name__ == "__main__":
    raise SystemExit(main())
