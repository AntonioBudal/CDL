"""EXP-055 — estilos para o Emuru: uma linha do GNHK de treino (``APPROVED``, CC BY 4.0) por
foto, com texto e no máximo 768 px de largura depois de levada a 64 px de altura. Nunca a letra
do autor nem o BRESSAY. Ambiente do subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso: ``python styles.py`` (grava ``estilos/`` e ``estilos.json``)
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-055")
SEED = "exp-055-estilos"
HEIGHT, MAX_WIDTH = 64, 768


def scaled_width(width: int, height: int) -> int:
    return max(1, round(width * HEIGHT / height))


def pick_styles(rows: list[dict], seed: str) -> list[dict]:
    """Uma linha por foto (``writer``), sorteada entre as que têm texto e cabem em 768 px; fotos
    sem nenhuma linha válida ficam de fora. Saída na ordem das fotos."""
    rng = random.Random(seed)
    by_photo: dict[str, list[dict]] = {}
    for row in sorted(rows, key=lambda r: r["item_id"]):
        if not (row["text"] or "").strip():
            continue
        if scaled_width(row["width"], row["height"]) > MAX_WIDTH:
            continue
        by_photo.setdefault(row["writer"], []).append(row)
    return [rng.choice(by_photo[photo]) for photo in sorted(by_photo)]


def main() -> int:
    from PIL import Image

    from tools.catalogo import Catalog

    sys.stdout.reconfigure(encoding="utf-8")
    out = WORK / "estilos"
    out.mkdir(parents=True, exist_ok=True)
    cat = Catalog()
    try:
        rows = []
        query = (
            "SELECT item_id, writer, text, sha256 FROM items WHERE source_id = 'gnhk'"
            " AND status = 'APPROVED' AND split = 'train' AND sha256 IS NOT NULL"
        )
        for item_id, writer, text, sha in cat.db.execute(query).fetchall():
            path = cat.file_path(sha)
            with Image.open(path) as image:
                width, height = image.size
            rows.append(
                {
                    "item_id": item_id,
                    "writer": writer,
                    "text": text,
                    "width": width,
                    "height": height,
                    "path": str(path),
                }
            )
    finally:
        cat.close()
    picked = pick_styles(rows, SEED)
    styles = []
    for index, row in enumerate(picked):
        sid = f"st{index:03d}"
        with Image.open(row["path"]) as image:
            image = image.convert("L").resize(
                (scaled_width(row["width"], row["height"]), HEIGHT), Image.Resampling.LANCZOS
            )
            image.save(out / f"{sid}.png")
        styles.append(
            {
                "id": sid,
                "item_id": row["item_id"],
                "text": row["text"],
                "image": str(out / f"{sid}.png"),
            }
        )
    (WORK / "estilos.json").write_text(json.dumps(styles, ensure_ascii=False, indent=0), "utf-8")
    print(json.dumps({"linhas_gnhk": len(rows), "fotos_com_estilo": len(styles)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
