"""EXP-045 — recorta as linhas do GNHK de treino como no GNHK teste (EXP-009: foto reduzida a lado
maior ≤ 2048, retângulo mínimo da linha desentortado por perspectiva). Grava os recortes e
``linhas.json`` em ``D:\\Leitorum-DI\\trabalho\\exp-045\\gnhk``. Ambiente do EXP-014 (``envs/ft``,
que tem OpenCV); os zips são só lidos.

Uso: ``python gnhk_crop.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
import zipfile
from pathlib import Path

import cv2
import gnhk
import numpy as np

DATA = Path("C:/Users/User/caderno/document-intelligence/dataset/raw/exp-007/gnhk")
OUT = Path("D:/Leitorum-DI/trabalho/exp-045/gnhk")
MAX_SIDE = 2048  # o mesmo do EXP-007/009

_CROP = Path(__file__).resolve().parents[2] / "EXP-009/harness/crop.py"
_spec = importlib.util.spec_from_file_location("exp009_crop", _CROP)
crop = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(crop)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    train = zipfile.ZipFile(DATA / "train_data.zip")
    test = zipfile.ZipFile(DATA / "test_data.zip")
    shared = gnhk.overlap(train.namelist(), test.namelist())
    if shared:
        raise SystemExit(f"fotos nos dois lados da divisão: {sorted(shared)[:5]}")
    target = OUT / "linhas"
    target.mkdir(parents=True, exist_ok=True)
    records, skipped, photos = [], 0, 0
    for name in sorted(n for n in train.namelist() if n.lower().endswith(".jpg")):
        photo = Path(name).stem
        image = cv2.imdecode(np.frombuffer(train.read(name), np.uint8), cv2.IMREAD_COLOR)
        scale = min(1.0, MAX_SIDE / max(image.shape[:2]))
        if scale < 1.0:
            size = (round(image.shape[1] * scale), round(image.shape[0] * scale))
            image = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
        found, dropped = gnhk.lines(json.loads(train.read(name[:-4] + ".json")))
        skipped += dropped
        photos += 1
        for line in found:
            key = f"{photo}-l{line['idx']:03d}"
            points = [[x * scale, y * scale] for x, y in line["points"]]
            path = target / f"{key}.png"
            cv2.imwrite(str(path), crop.crop_line(image, points))
            records.append({"key": key, "photo": photo, "image": str(path), "text": line["text"]})
        if photos % 100 == 0:
            print(f"{photos} fotos, {len(records)} linhas", flush=True)
    summary = {"fotos": photos, "linhas": len(records), "puladas": skipped, "sobreposicao": 0}
    (OUT / "linhas.json").write_text(json.dumps(records, ensure_ascii=False), "utf-8")
    (OUT / "recorte.json").write_text(json.dumps(summary, indent=1), "utf-8")
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
