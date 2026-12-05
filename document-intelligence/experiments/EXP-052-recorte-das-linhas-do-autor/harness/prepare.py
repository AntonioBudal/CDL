"""EXP-052 — recortes A0 (retângulo reto, como no EXP-031P), A1 (retângulo com fora do polígono
pintado da mediana da página) e A2 (polígono endireitado por perspectiva) das 62 linhas do autor, e
a tinta fora do polígono no A0. A anotação e as páginas só são lidas; os recortes vão para
``D:/Leitorum-DI/trabalho/exp-052`` (fora do Git). Imprime só números. Ambiente do EXP-014
(``envs/ft``).

Uso: ``python prepare.py``
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import fill_ratio, order_quad, rect_size, top_slope_degrees  # noqa: E402

DI_MAIN = Path("C:/Users/User/caderno/document-intelligence")
WORK = Path("D:/Leitorum-DI/trabalho/exp-052")
AUTHOR_PAGES = ("p10", "p11", "p14", "p15")
CROPS = ("A0", "A1", "A2")


def clean_author(text: str) -> str:
    """O mesmo texto de referência do EXP-031P: 1ª passada sem as marcas."""
    return " ".join(text.replace("[?]", "").replace("$", "").split())


def crops(gray: np.ndarray, polygon: list, background: int) -> tuple[dict, float]:
    xs = [p[0] for p in polygon]
    ys = [p[1] for p in polygon]
    x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
    a0 = gray[y0:y1, x0:x1].copy()
    mask = np.zeros_like(a0)
    shifted = np.array([[p[0] - x0, p[1] - y0] for p in polygon], dtype=np.float32)
    cv2.fillPoly(mask, [np.round(shifted).astype(np.int32)], 255)
    a1 = a0.copy()
    a1[mask == 0] = background
    quad = np.array(order_quad(polygon), dtype=np.float32)
    w, h = rect_size(polygon)
    target = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], dtype=np.float32)
    matrix = cv2.getPerspectiveTransform(quad, target)
    a2 = cv2.warpPerspective(
        gray, matrix, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
    )
    _, ink = cv2.threshold(a0, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    dark = int((ink > 0).sum())
    outside = int(((ink > 0) & (mask == 0)).sum())
    return {"A0": a0, "A1": a1, "A2": a2}, round(outside / max(1, dark), 4)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sets = {c: [] for c in CROPS}
    lines = []
    for pid in AUTHOR_PAGES:
        doc = json.loads((DI_MAIN / "dataset/raw/anotacao" / f"{pid}.json").read_text("utf-8"))
        with Image.open(DI_MAIN / "dataset/processed/anotacao/imagens" / f"{pid}.jpg") as image:
            gray = np.array(image.convert("L"))
        background = int(np.median(gray))
        for line in sorted(doc["lines"], key=lambda ln: ln["order"]):
            line_id = f"{pid}:{line['line_id']}"
            images, outside = crops(gray, line["polygon"], background)
            for crop, img in images.items():
                out = WORK / crop / "autor" / f"{pid}-{line['line_id']}.png"
                out.parent.mkdir(parents=True, exist_ok=True)
                Image.fromarray(img).save(out)
                sets[crop].append(
                    {"id": line_id, "image": str(out), "text": clean_author(line["pass1"]["text"])}
                )
            lines.append(
                {
                    "id": line_id,
                    "fracao_poligono": fill_ratio(line["polygon"]),
                    "tinta_fora": outside,
                    "inclinacao_graus": top_slope_degrees(line["polygon"]),
                    "altura": {c: int(img.shape[0]) for c, img in images.items()},
                }
            )
    for crop, items in sets.items():
        (WORK / crop / "autor.json").write_text(json.dumps(items, ensure_ascii=False), "utf-8")
    summary = {
        "linhas": len(lines),
        "tinta_fora_mediana": statistics.median(x["tinta_fora"] for x in lines),
        "altura_mediana": {c: statistics.median(x["altura"][c] for x in lines) for c in CROPS},
        "inclinacao_mediana_abs": statistics.median(abs(x["inclinacao_graus"]) for x in lines),
    }
    (WORK / "preparo.json").write_text(
        json.dumps({"resumo": summary, "linhas": lines}, indent=1), "utf-8"
    )
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
