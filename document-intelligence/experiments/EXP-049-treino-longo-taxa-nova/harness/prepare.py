"""EXP-049 — abre um ciclo ``experimento`` por semente com os itens exatos do G1 (run-0011 do
EXP-045), copia a lista do G1 com o nome de cada treino e as medidas do EXP-031P. Ambiente do
subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso: ``python prepare.py``
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-049")
WORK045 = Path("D:/Leitorum-DI/trabalho/exp-045")
WORK031 = Path("D:/Leitorum-DI/trabalho/exp-031p")
G1_RUN = "run-0011-20261125"
RECIPE = (
    "exp-049 lista do G1, 1568 passos x 16 (cópias a cada 392), lr 2.5e-5, margem 640, semente {}"
)
SEEDS = (1234, 4321)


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
        for seed in SEEDS:
            name = f"T-s{seed}"
            report["runs"][name] = cat.start_run(
                "experimento",
                item_ids=item_ids,
                recipe=RECIPE.format(seed),
                commit=commit(),
                seed=seed,
                notes=f"EXP-049 {name}: lista do G1 ({G1_RUN}), treino longo com taxa 2,5e-5",
            )
            shutil.copyfile(WORK045 / "listas" / "G1.json", WORK / "listas" / f"{name}.json")
    finally:
        cat.close()
    (WORK / "preparo.json").write_text(json.dumps(report, indent=1), "utf-8")
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
