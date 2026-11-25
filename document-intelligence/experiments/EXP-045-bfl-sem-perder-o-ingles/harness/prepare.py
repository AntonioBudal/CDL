"""EXP-045 — monta as listas G1–G3 pelo catálogo (cada uma é um ciclo ``experimento``) e copia as
medidas do EXP-031P. Ambiente do subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso: ``python prepare.py``
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

_PICK = Path(__file__).resolve().parents[2] / "EXP-044-portugues-perto-do-dominio/harness/pick.py"
_spec = importlib.util.spec_from_file_location("exp044_pick", _PICK)
pick = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pick)

WORK = Path("D:/Leitorum-DI/trabalho/exp-045")
WORK044 = Path("D:/Leitorum-DI/trabalho/exp-044")
WORK031 = Path("D:/Leitorum-DI/trabalho/exp-031p")
SEED = "exp-045"
RECIPE = "exp-045 392 passos x 16, lr {lr}, margem 640, semente 1234"
# Condições com lista nova: linhas por fonte (cota igual por pessoa na BFL, por foto no GNHK).
SIZES = {
    "G1": {"ufpr-bfl": 6000, "gnhk": 2000},
    "G2": {"ufpr-bfl": 4000, "gnhk": 4000},
}
LR = {"G1": "5e-5", "G2": "5e-5", "G3": "2.5e-5"}


def commit() -> str:
    out = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False
    )
    return out.stdout.strip() or "?"


def pool(cat, source_id: str, charset: set[str]) -> list[tuple[str, str]]:
    rows = cat.db.execute(
        "SELECT item_id, text, writer FROM items WHERE source_id = ?"
        " AND status IN ('APPROVED', 'EXPERIMENT_ONLY') AND sha256 IS NOT NULL ORDER BY item_id",
        (source_id,),
    )
    return [(i, w) for i, t, w in rows if pick.groups.valid_text(t, charset)]


def entries(cat, item_ids: list[str]) -> list[dict]:
    out = []
    for item_id in item_ids:
        row = cat.item(item_id)
        out.append({"id": item_id, "image": str(cat.file_path(row["sha256"])), "text": row["text"]})
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    charset = pick.groups.load_charset(WORK031 / "charset.json")
    (WORK / "listas").mkdir(parents=True, exist_ok=True)
    shutil.copytree(WORK031 / "medida", WORK / "medida", dirs_exist_ok=True)
    from tools.catalogo import Catalog  # aqui: os testes importam o módulo sem o catálogo

    report = {"runs": {}}
    cat = Catalog()
    try:
        available = {s: pool(cat, s, charset) for s in ("ufpr-bfl", "gnhk")}
        report["disponivel"] = {s: len(rows) for s, rows in available.items()}
        for condition, parts in SIZES.items():
            item_ids, counts = [], {}
            for source_id, size in parts.items():
                ids = pick.by_key(available[source_id], size, f"{SEED}-{source_id}")
                item_ids += ids
                counts[source_id] = len(ids)
            run_id = cat.start_run(
                "experimento",
                item_ids=item_ids,
                recipe=RECIPE.format(lr=LR[condition]),
                commit=commit(),
                seed=1234,
                notes=f"EXP-045 {condition}: {counts}",
            )
            (WORK / "listas" / f"{condition}.json").write_text(
                json.dumps(entries(cat, item_ids), ensure_ascii=False), "utf-8"
            )
            report["runs"][condition] = run_id
            report[condition] = {"lines": len(item_ids), "parts": counts, "run_id": run_id}
        # G3: a mesma lista do D2 do EXP-044, com metade da taxa.
        prepared044 = json.loads((WORK044 / "preparo.json").read_text(encoding="utf-8"))
        d2_run = prepared044["runs"]["D2"]
        d2_ids = [r["item_id"] for r in cat.run_items(d2_run)]
        run_id = cat.start_run(
            "experimento",
            item_ids=d2_ids,
            recipe=RECIPE.format(lr=LR["G3"]),
            commit=commit(),
            seed=1234,
            notes=f"EXP-045 G3: lista do D2 do EXP-044 ({d2_run}), taxa 2,5e-5",
        )
        shutil.copyfile(WORK044 / "listas" / "D2.json", WORK / "listas" / "G3.json")
        report["runs"]["G3"] = run_id
        report["G3"] = {"lines": len(d2_ids), "parts": {"D2": len(d2_ids)}, "run_id": run_id}
    finally:
        cat.close()
    (WORK / "preparo.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
