"""EXP-048 — abre um ciclo ``experimento`` por treino novo com os itens exatos do G1 (run-0011 do
EXP-045), copia a lista do G1 com o nome da condição e as medidas do EXP-031P. Ambiente do
subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso: ``python prepare.py``
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-048")
WORK045 = Path("D:/Leitorum-DI/trabalho/exp-045")
WORK031 = Path("D:/Leitorum-DI/trabalho/exp-031p")
G1_RUN = "run-0011-20261125"
RECIPE = "exp-048 lista do G1, 392 passos x 16, lr {lr}, margem 640, semente {seed}"
RUNS = {
    "G1-s4321": {"lr": "5e-5", "seed": 4321},
    "R1": {"lr": "2.5e-5", "seed": 1234},
    "R1-s4321": {"lr": "2.5e-5", "seed": 4321},
}


def commit() -> str:
    out = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False
    )
    return out.stdout.strip() or "?"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    (WORK / "listas").mkdir(parents=True, exist_ok=True)
    shutil.copytree(WORK031 / "medida", WORK / "medida", dirs_exist_ok=True)
    from tools.catalogo import Catalog  # aqui: os testes importam o módulo sem o catálogo

    report = {"origem": G1_RUN, "runs": {}}
    cat = Catalog()
    try:
        item_ids = [row["item_id"] for row in cat.run_items(G1_RUN)]
        report["linhas"] = len(item_ids)
        for condition, recipe in RUNS.items():
            report["runs"][condition] = cat.start_run(
                "experimento",
                item_ids=item_ids,
                recipe=RECIPE.format(**recipe),
                commit=commit(),
                seed=recipe["seed"],
                notes=f"EXP-048 {condition}: lista do G1 ({G1_RUN}), taxa {recipe['lr']}",
            )
            shutil.copyfile(WORK045 / "listas" / "G1.json", WORK / "listas" / f"{condition}.json")
    finally:
        cat.close()
    (WORK / "preparo.json").write_text(json.dumps(report, indent=1), "utf-8")
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
