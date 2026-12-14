"""EXP-064 — exporta os quatro leitores para ONNX (roteiro do EXP-061: opset 17, lote e largura
dinâmicos, ``character`` nos metadados), mede a diferença PyTorch × ONNX e confere se o R1p repete
os pesos do R1 (EXP-048), tensor a tensor. Ambiente do EXP-014 (``envs/ft``). Saída em
``D:/Leitorum-DI/modelos/exp-064/onnx``; no Git, só ``export.json`` (números e SHA-256).

Uso: ``python export.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
MODELS = Path("D:/Leitorum-DI/modelos/exp-064")
R1 = {"R1p": "R1.pt", "R1p-s4321": "R1-s4321.pt"}
CONDS = ("R1p", "R1p-s4321", "B1", "B1-s4321")
OUT = HERE.parent / "export.json"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def same_weights(a: dict, b: dict) -> dict:
    """Diferença máxima entre dois ``state_dict`` com as mesmas chaves."""
    if a.keys() != b.keys():
        return {"mesmas_chaves": False, "dif_max": None, "iguais": False}
    gap = max(float((a[k].float() - b[k].float()).abs().max()) if a[k].numel() else 0.0 for k in a)
    return {"mesmas_chaves": True, "dif_max": gap, "iguais": gap == 0.0}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    torch.set_num_threads(4)
    e61 = _load(
        EXPERIMENTS / "EXP-061-leitor-approved-com-modelo-de-lingua/harness/export.py", "e61"
    )
    e61.WORK = MODELS  # o ONNX vai para MODELS/onnx
    report = json.loads(OUT.read_text("utf-8")) if OUT.is_file() else {}
    report.update(torch=torch.__version__, tolerancia=e61.TOLERANCE)
    for cond in CONDS:
        if cond in report:
            continue
        e61.wait_ram(1.5e9)
        weights = MODELS / f"{cond}.pt"
        entry = e61.export(cond, weights)
        # o roteiro do EXP-061 grava ``E1-<nome>.onnx``; o arquivo fica com o nome da condição
        (MODELS / "onnx" / f"E1-{cond}.onnx").replace(MODELS / "onnx" / f"{cond}.onnx")
        if cond in R1:
            entry["igual_ao_r1"] = same_weights(
                torch.load(weights, map_location="cpu", weights_only=True),
                torch.load(
                    Path("D:/Leitorum-DI/modelos/exp-048") / R1[cond],
                    map_location="cpu",
                    weights_only=True,
                ),
            )
        report[cond] = entry
        print(cond, json.dumps(entry), flush=True)
        OUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    if not all(report[c]["confere"] for c in CONDS):
        raise SystemExit("a exportação mudou a saída")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
