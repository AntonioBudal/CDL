"""EXP-053 — recortes P0, P15, P30 e P50: polígono de cada linha do autor estendido para cima e para
baixo e endireitado como no A2 do EXP-052; conferência do P0 com o A2 e tinta na borda do P0. A
anotação e as páginas só são lidas; os recortes vão para ``D:/Leitorum-DI/trabalho/exp-053``
(fora do Git). Imprime só números. Ambiente do EXP-014 (``envs/ft``).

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
from geometry import expand_quad, rect_size  # noqa: E402

DI_MAIN = Path("C:/Users/User/caderno/document-intelligence")
WORK = Path("D:/Leitorum-DI/trabalho/exp-053")
A2 = Path("D:/Leitorum-DI/trabalho/exp-052/A2/autor.json")
AUTHOR_PAGES = ("p10", "p11", "p14", "p15")
LEVELS = {"P0": 0.0, "P15": 0.15, "P30": 0.30, "P50": 0.50}


def clean_author(text: str) -> str:
    """O mesmo texto de referência do EXP-031P: 1ª passada sem as marcas."""
    return " ".join(text.replace("[?]", "").replace("$", "").split())


def straighten(gray: np.ndarray, polygon: list, p: float) -> np.ndarray:
    quad = expand_quad(polygon, p)
    w, h = rect_size(quad)
    target = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], dtype=np.float32)
    matrix = cv2.getPerspectiveTransform(np.array(quad, dtype=np.float32), target)
    return cv2.warpPerspective(
        gray, matrix, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
    )


def edge_ink(crop: np.ndarray) -> float:
    """Colunas com pixel escuro (Otsu) na primeira ou na última linha ÷ largura."""
    _, ink = cv2.threshold(crop, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    touching = (ink[0] > 0) | (ink[-1] > 0)
    return round(float(touching.mean()), 4)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sets = {lv: [] for lv in LEVELS}
    lines = []
    for pid in AUTHOR_PAGES:
        doc = json.loads((DI_MAIN / "dataset/raw/anotacao" / f"{pid}.json").read_text("utf-8"))
        with Image.open(DI_MAIN / "dataset/processed/anotacao/imagens" / f"{pid}.jpg") as image:
            gray = np.array(image.convert("L"))
        for line in sorted(doc["lines"], key=lambda ln: ln["order"]):
            line_id = f"{pid}:{line['line_id']}"
            heights = {}
            for level, p in LEVELS.items():
                crop = straighten(gray, line["polygon"], p)
                out = WORK / level / "autor" / f"{pid}-{line['line_id']}.png"
                out.parent.mkdir(parents=True, exist_ok=True)
                Image.fromarray(crop).save(out)
                text = clean_author(line["pass1"]["text"])
                sets[level].append({"id": line_id, "image": str(out), "text": text})
                heights[level] = int(crop.shape[0])
                if level == "P0":
                    border = edge_ink(crop)
            lines.append({"id": line_id, "altura": heights, "tinta_na_borda": border})
    for level, items in sets.items():
        (WORK / level / "autor.json").write_text(json.dumps(items, ensure_ascii=False), "utf-8")
    a2 = {i["id"]: i for i in json.loads(A2.read_text(encoding="utf-8"))}
    same = sum(
        np.array_equal(np.array(Image.open(x["image"])), np.array(Image.open(a2[x["id"]]["image"])))
        and x["text"] == a2[x["id"]]["text"]
        for x in sets["P0"]
    )
    summary = {
        "linhas": len(lines),
        "p0_igual_ao_a2": same,
        "altura_mediana": {lv: statistics.median(x["altura"][lv] for x in lines) for lv in LEVELS},
        "tinta_na_borda_mediana": statistics.median(x["tinta_na_borda"] for x in lines),
    }
    (WORK / "preparo.json").write_text(
        json.dumps({"resumo": summary, "linhas": lines}, indent=1), "utf-8"
    )
    print(json.dumps(summary))
    return 0 if same == len(lines) else 1


if __name__ == "__main__":
    raise SystemExit(main())
