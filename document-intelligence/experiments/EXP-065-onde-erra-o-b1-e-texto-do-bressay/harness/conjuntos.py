"""EXP-065 — o conjunto de desenvolvimento do BRESSAY: a validação oficial (154 páginas) menos
as 500 linhas da validação congelada (``splits/validacao-v1.json``). Confere o SHA-256 das 500 que
saem e que nenhuma página está no treino do catálogo. Grava ``dev.json`` só no D:.

Uso: ``python conjuntos.py``
"""

from __future__ import annotations

import hashlib
import json
import sys

from comum import DI, DI_MAIN, FROZEN_VAL, VAL_OFFICIAL, WORK, page_of, read_json, write_json


class DevClashError(ValueError):
    """Uma linha do desenvolvimento é de página do treino."""


def dev_lines(official: list[dict], frozen_ids: set[str], training_pages: set[str]) -> list[dict]:
    """As linhas da validação oficial fora da congelada; para se alguma página for do treino."""
    clash = sorted({page_of(x["id"]) for x in official} & training_pages)
    if clash:
        raise DevClashError(f"{len(clash)} páginas da validação estão no treino: {clash[:3]}")
    missing = frozen_ids - {x["id"] for x in official}
    if missing:
        raise ValueError(f"{len(missing)} ids congelados fora da validação oficial")
    return [x for x in official if x["id"] not in frozen_ids]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(DI))
    from tools.catalogo.catalog import Catalog

    official = read_json(VAL_OFFICIAL)
    frozen = read_json(FROZEN_VAL)["conjuntos"]["bressay_val"]
    by_id = {x["id"]: x for x in official}
    for entry in frozen:
        image = DI_MAIN / by_id[entry["id"]]["image"]
        if hashlib.sha256(image.read_bytes()).hexdigest() != entry["sha256"]:
            raise SystemExit(f"SHA-256 congelado não confere: {entry['id']}")
    cat = Catalog()
    try:
        training_pages = {
            row[0]
            for row in cat.db.execute(
                "SELECT writer FROM items WHERE source_id = 'upe-bressay' AND split = 'train'"
            )
        }
    finally:
        cat.close()
    dev = dev_lines(official, {x["id"] for x in frozen}, training_pages)
    dev = [{**x, "image": str(DI_MAIN / x["image"])} for x in dev]
    write_json(WORK / "dev.json", dev, indent=None)
    info = {
        "validacao_oficial": len(official),
        "congeladas": len(frozen),
        "dev": len(dev),
        "paginas_dev": len({page_of(x["id"]) for x in dev}),
        "paginas_treino": len(training_pages),
    }
    write_json(WORK / "conjuntos.json", info)
    print(json.dumps(info))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
