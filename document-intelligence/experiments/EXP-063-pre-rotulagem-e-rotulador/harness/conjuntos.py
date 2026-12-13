"""EXP-063 — conjuntos novos de medida a partir do catálogo: LdoD inteiro (``ldod-uc``) e 500 linhas
da TraPrInq (``zenodo-traprinq``, sorteio ``exp-063``). Grava ``conjuntos.json`` só no D: (caminhos
das imagens e transcrições, fora do Git). As validações congeladas (BRESSAY val 500 e GNHK val 500)
vêm das probabilidades do EXP-059 e do EXP-061, conferidas contra ``splits/validacao-v1.json``.

Uso: ``uv run python conjuntos.py``
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools.catalogo.catalog import Catalog  # noqa: E402

WORK = Path("D:/Leitorum-DI/trabalho/exp-063")
MANIFEST = ROOT / "splits" / "validacao-v1.json"
PROBS = {
    "site": Path("D:/Leitorum-DI/trabalho/exp-059/probs"),
    "e1": Path("D:/Leitorum-DI/trabalho/exp-061/probs-s4321"),
}
SOURCES = {"ldod": ("ldod-uc", None), "traprinq": ("zenodo-traprinq", 500)}
VAL_KEYS = {"validacao": "bressay_val", "validacao_gnhk": "gnhk_val"}
SEED = "exp-063"


def check_validation() -> dict:
    """Os ids das probabilidades reaproveitadas são os do manifesto congelado."""
    manifest = json.loads(MANIFEST.read_text("utf-8"))
    out = {}
    for name, key in VAL_KEYS.items():
        ids = [x["id"] for x in manifest["conjuntos"][key]]
        for reader, folder in PROBS.items():
            rows = json.loads((folder / f"{name}.json").read_text("utf-8"))
            if sorted(r["id"] for r in rows) != sorted(ids):
                raise SystemExit(f"{reader}/{name}: ids diferentes do manifesto")
        out[name] = len(ids)
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    catalog = Catalog()
    sets = {}
    for name, (source, size) in SOURCES.items():
        rows = catalog.db.execute(
            "SELECT item_id, sha256, text FROM items WHERE source_id = ? AND status = 'APPROVED'"
            " AND sha256 IS NOT NULL AND text IS NOT NULL ORDER BY item_id",
            (source,),
        ).fetchall()
        if size:
            rows = sorted(random.Random(SEED).sample(rows, size), key=lambda r: r["item_id"])
        sets[name] = [
            {"id": r["item_id"], "image": str(catalog.file_path(r["sha256"])), "text": r["text"]}
            for r in rows
        ]
    catalog.close()
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "conjuntos.json").write_text(json.dumps(sets, ensure_ascii=False), "utf-8")
    print(json.dumps({**{k: len(v) for k, v in sets.items()}, **check_validation()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
