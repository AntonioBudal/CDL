"""EXP-064 — monta as listas do R1p e do B1 pelo catálogo e abre um ciclo ``produto`` por treino.

* R1p: a lista do G1 (itens exatos do run-0011), no mesmo arquivo e na mesma ordem que o R1 usou
  (``exp-045/listas/G1.json``), para repetir o treino;
* B1: a mesma lista + 8.000 linhas do BRESSAY treino, com cota igual por pessoa (todas as 647).

O ciclo ``produto`` só aceita itens ``APPROVED``, e o portão ``promover-conferir`` tem de passar já
na abertura. Ambiente do subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso: ``python preparar.py``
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

WORK = Path("D:/Leitorum-DI/trabalho/exp-064")
WORK045 = Path("D:/Leitorum-DI/trabalho/exp-045")
WORK031 = Path("D:/Leitorum-DI/trabalho/exp-031p")
G1_RUN = "run-0011-20261125"
BRESSAY_LINES = 8000
SEED = "exp-064"
RECIPE = "exp-064 {cond}: {steps} passos x 16, lr 2.5e-5, margem 640, semente {seed}"
RUNS = {
    "R1p": {"lista": "R1p", "seed": 1234, "steps": 392},
    "R1p-s4321": {"lista": "R1p", "seed": 4321, "steps": 392},
    "B1": {"lista": "B1", "seed": 1234, "steps": 784},
    "B1-s4321": {"lista": "B1", "seed": 4321, "steps": 784},
}


def commit() -> str:
    out = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False
    )
    return out.stdout.strip() or "?"


def choose_bressay(rows: list[tuple[str, str]], size: int = BRESSAY_LINES) -> list[str]:
    """``rows`` = (item_id, pessoa). Cota igual por pessoa; falha se alguma pessoa ficar de fora."""
    chosen = pick.by_key(rows, size, f"{SEED}-bressay")
    people = {person for _, person in rows}
    covered = {person for item_id, person in rows if item_id in set(chosen)}
    if covered != people:
        raise ValueError(f"{len(people - covered)} pessoas sem linha na lista")
    return chosen


def only_approved(statuses: dict[str, str]) -> None:
    bad = sorted(i for i, s in statuses.items() if s != "APPROVED")
    if bad:
        raise ValueError(f"{len(bad)} itens fora de APPROVED, ex.: {bad[0]}")


def entries(cat, item_ids: list[str]) -> list[dict]:
    out = []
    for item_id in item_ids:
        row = cat.item(item_id)
        out.append({"id": item_id, "image": str(cat.file_path(row["sha256"])), "text": row["text"]})
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    from tools.catalogo import Catalog  # aqui: os testes importam o módulo sem o catálogo

    charset = pick.groups.load_charset(WORK031 / "charset.json")
    (WORK / "listas").mkdir(parents=True, exist_ok=True)
    shutil.copytree(WORK031 / "medida", WORK / "medida", dirs_exist_ok=True)
    cat = Catalog()
    report: dict = {"runs": {}}
    try:
        g1 = json.loads((WORK045 / "listas" / "G1.json").read_text("utf-8"))
        g1_ids = [e["id"] for e in g1]
        if set(g1_ids) != {r["item_id"] for r in cat.run_items(G1_RUN)}:
            raise ValueError("a lista G1.json difere dos itens do run-0011")
        rows = cat.db.execute(
            "SELECT item_id, text, writer FROM items WHERE source_id = 'upe-bressay'"
            " AND split = 'train' AND status = 'APPROVED' AND sha256 IS NOT NULL ORDER BY item_id"
        ).fetchall()
        pool = [(i, w) for i, t, w in rows if pick.groups.valid_text(t, charset)]
        report["bressay"] = {
            "linhas": len(rows),
            "no_dicionario": len(pool),
            "pessoas": len({w for _, w in pool}),
        }
        chosen = choose_bressay(pool)
        lists = {"R1p": g1_ids, "B1": g1_ids + chosen}
        for ids in lists.values():
            only_approved({i: cat.item(i)["status"] for i in ids})
        (WORK / "listas" / "R1p.json").write_text(json.dumps(g1, ensure_ascii=False), "utf-8")
        (WORK / "listas" / "B1.json").write_text(
            json.dumps(g1 + entries(cat, chosen), ensure_ascii=False), "utf-8"
        )
        for cond, spec in RUNS.items():
            if cond != spec["lista"]:
                shutil.copyfile(
                    WORK / "listas" / f"{spec['lista']}.json", WORK / "listas" / f"{cond}.json"
                )
            run_id = cat.start_run(
                "produto",
                item_ids=lists[spec["lista"]],
                recipe=RECIPE.format(cond=cond, **spec),
                commit=commit(),
                seed=spec["seed"],
                notes=f"EXP-064 {cond}: lista {spec['lista']} ({len(lists[spec['lista']])} linhas)",
            )
            ok, problems = cat.check_promotion(run_id)
            if not ok:
                raise ValueError(f"{run_id} não passa no portão: {problems[:3]}")
            report["runs"][cond] = {"run_id": run_id, "linhas": len(lists[spec["lista"]]), **spec}
    finally:
        cat.close()
    (WORK / "preparo.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
