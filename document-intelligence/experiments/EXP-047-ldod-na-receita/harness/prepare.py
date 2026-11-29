"""EXP-047 — monta as listas L1 e L2 pelo catálogo (cada uma é um ciclo ``experimento``) e copia as
medidas do EXP-031P. Ambiente do subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso: ``python prepare.py`` | ``python prepare.py --repetir L1:4321``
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

WORK = Path("D:/Leitorum-DI/trabalho/exp-047")
WORK031 = Path("D:/Leitorum-DI/trabalho/exp-031p")
SEED = "exp-047"
RECIPE = "exp-047 392 passos x 16, lr 5e-5, margem 640, semente 1234"
PORTUGUESE = 6000
LDOD_CAP = 3000
GNHK_L1 = 2000


def sizes(ldod_available: int) -> dict[str, dict[str, int]]:
    """L1: BFL + LdoD = 6 mil (LdoD até 3 mil), GNHK 2 mil. L2: todo o LdoD + GNHK na proporção
    75/25."""
    ldod_l1 = min(LDOD_CAP, ldod_available)
    return {
        "L1": {"ufpr-bfl": PORTUGUESE - ldod_l1, "ldod-uc": ldod_l1, "gnhk": GNHK_L1},
        "L2": {"ldod-uc": ldod_available, "gnhk": round(ldod_available / 3)},
    }


def commit() -> str:
    out = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False
    )
    return out.stdout.strip() or "?"


def pool(cat, source_id: str, charset: set[str]) -> list[tuple[str, str, str]]:
    rows = cat.db.execute(
        "SELECT item_id, text, writer, status FROM items WHERE source_id = ?"
        " AND status IN ('APPROVED', 'EXPERIMENT_ONLY') AND sha256 IS NOT NULL ORDER BY item_id",
        (source_id,),
    )
    return [(i, w, s) for i, t, w, s in rows if pick.groups.valid_text(t, charset)]


def entries(cat, item_ids: list[str]) -> list[dict]:
    out = []
    for item_id in item_ids:
        row = cat.item(item_id)
        out.append({"id": item_id, "image": str(cat.file_path(row["sha256"])), "text": row["text"]})
    return out


def repeat(spec: str) -> int:
    """Regra de ruído da spec: mesma lista, outra semente de treino, ciclo novo no catálogo.
    ``L1:4321`` → lista ``L1-s4321``."""
    from tools.catalogo import Catalog

    condition, seed = spec.split(":")
    name = f"{condition}-s{seed}"
    path = WORK / "preparo.json"
    prepared = json.loads(path.read_text(encoding="utf-8"))
    cat = Catalog()
    try:
        item_ids = [row["item_id"] for row in cat.run_items(prepared["runs"][condition])]
        run_id = cat.start_run(
            "experimento",
            item_ids=item_ids,
            recipe=RECIPE.replace("semente 1234", f"semente {seed}"),
            commit=commit(),
            seed=int(seed),
            notes=f"EXP-047 {name}: repetição de {condition} com outra semente",
        )
    finally:
        cat.close()
    lists = WORK / "listas"
    (lists / f"{name}.json").write_bytes((lists / f"{condition}.json").read_bytes())
    prepared["runs"][name] = run_id
    prepared[name] = {**prepared[condition], "run_id": run_id, "seed": int(seed)}
    path.write_text(json.dumps(prepared, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps({name: prepared[name]}, indent=1, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--repetir", help="repete uma condição com outra semente (ex.: L1:4321)")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.repetir:
        return repeat(args.repetir)
    charset = pick.groups.load_charset(WORK031 / "charset.json")
    (WORK / "listas").mkdir(parents=True, exist_ok=True)
    shutil.copytree(WORK031 / "medida", WORK / "medida", dirs_exist_ok=True)
    from tools.catalogo import Catalog  # aqui: os testes importam o módulo sem o catálogo

    report = {"runs": {}}
    cat = Catalog()
    try:
        available = {s: pool(cat, s, charset) for s in ("ufpr-bfl", "ldod-uc", "gnhk")}
        report["disponivel"] = {s: len(rows) for s, rows in available.items()}
        for condition, parts in sizes(len(available["ldod-uc"])).items():
            item_ids, counts, statuses = [], {}, set()
            for source_id, size in parts.items():
                rows = [(i, w) for i, w, _ in available[source_id]]
                ids = pick.by_key(rows, size, f"{SEED}-{condition}-{source_id}")
                item_ids += ids
                counts[source_id] = len(ids)
                chosen = set(ids)
                statuses |= {s for i, _, s in available[source_id] if i in chosen}
            if condition == "L2" and statuses != {"APPROVED"}:
                raise SystemExit(f"L2 deveria ser só APPROVED: {statuses}")
            run_id = cat.start_run(
                "experimento",
                item_ids=item_ids,
                recipe=RECIPE,
                commit=commit(),
                seed=1234,
                notes=f"EXP-047 {condition}: {counts}",
            )
            (WORK / "listas" / f"{condition}.json").write_text(
                json.dumps(entries(cat, item_ids), ensure_ascii=False), "utf-8"
            )
            report["runs"][condition] = run_id
            report[condition] = {
                "lines": len(item_ids),
                "parts": counts,
                "status": sorted(statuses),
                "run_id": run_id,
            }
    finally:
        cat.close()
    (WORK / "preparo.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
