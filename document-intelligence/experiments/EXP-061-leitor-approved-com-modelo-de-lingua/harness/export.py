"""EXP-061 — exporta o E1 do EXP-056 (duas sementes) para ONNX e mede a diferença PyTorch × ONNX.

Ambiente do EXP-014 (``envs/ft``). Mesmo roteiro do EXP-017: opset 17, lote e largura dinâmicos, a
lista de caracteres do PP-OCRv6 small nos metadados (``character``). Saída fora do Git, em
``D:/Leitorum-DI/trabalho/exp-061/onnx``; no Git, só ``export.json`` (números e SHA-256).

Uso: ``python export.py``
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
import torch

EXPERIMENTS_MAIN = Path("C:/Users/User/caderno/document-intelligence/experiments")
sys.path.insert(0, str(EXPERIMENTS_MAIN / "EXP-014/harness"))
sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "EXP-031P-quais-fontes-ajudam/harness")
)
from model import ONNX_MODEL, freeze_batchnorm, load  # noqa: E402
from train import wait_ram  # noqa: E402

WORK = Path("D:/Leitorum-DI/trabalho/exp-061")
MODELS = Path("D:/Leitorum-DI/modelos/exp-056")
SEEDS = {"s1234": "E1.pt", "s4321": "E1-s4321.pt"}
WIDTHS = (320, 640, 960, 1280, 1600, 2240, 3200)
TOLERANCE = 1e-3
OUT = Path(__file__).resolve().parents[1] / "export.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export(seed: str, weights: Path) -> dict:
    model, _ = load()
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    freeze_batchnorm(model)
    model.eval()
    out = WORK / "onnx" / f"E1-{seed}.onnx"
    out.parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        model,
        (torch.zeros(1, 3, 48, 640),),
        str(out),
        input_names=["x"],
        output_names=["probs"],
        dynamic_axes={"x": {0: "batch", 3: "width"}, "probs": {0: "batch", 1: "steps"}},
        opset_version=17,
        dynamo=False,
    )
    graph = onnx.load(str(out))
    original = {p.key: p.value for p in onnx.load(str(ONNX_MODEL)).metadata_props}
    entry = graph.metadata_props.add()
    entry.key, entry.value = "character", original["character"]
    onnx.save(graph, str(out))
    session = ort.InferenceSession(str(out), providers=["CPUExecutionProvider"])
    rng = np.random.default_rng(61)
    gaps = {}
    for width in WIDTHS:
        x = rng.uniform(-1, 1, (2, 3, 48, width)).astype(np.float32)
        x[:, :, :, width // 2 :] = 0  # metade com margem vazia, como na leitura
        with torch.no_grad():
            expected = model(torch.from_numpy(x)).numpy()
        gaps[str(width)] = float(np.abs(expected - session.run(None, {"x": x})[0]).max())
    return {
        "pesos_sha256": sha256(weights),
        "onnx_sha256": sha256(out),
        "onnx_bytes": out.stat().st_size,
        "dif_max_por_largura": gaps,
        "confere": max(gaps.values()) <= TOLERANCE,
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    torch.set_num_threads(4)
    report = {"torch": torch.__version__, "onnxruntime": ort.__version__, "tolerancia": TOLERANCE}
    for seed, name in SEEDS.items():
        wait_ram(1.5e9)
        report[seed] = export(seed, MODELS / name)
        print(seed, json.dumps(report[seed]), flush=True)
    OUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    if not all(report[s]["confere"] for s in SEEDS):
        raise SystemExit("a exportação mudou a saída")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
