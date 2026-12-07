"""EXP-056 — listas do E1 e do F1 (linhas geradas + as 2 mil do GNHK da lista R1 do EXP-048), as
medidas do EXP-031P e um ciclo ``experimento`` por condição no catálogo, com os itens do GNHK; as
linhas geradas ficam fora do catálogo, descritas nas notas. É o ``prepare`` do EXP-055 com os nomes
do EXP-056. Ambiente do subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso: ``python prepare.py [--seed 1234]``
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-056")
WORK031 = Path("D:/Leitorum-DI/trabalho/exp-031p")
R1_LIST = Path("D:/Leitorum-DI/trabalho/exp-048/listas/R1.json")
RECIPE = "exp-056 {cond}: 392 passos x 16, lr 2.5e-5, margem 640, semente {seed}"


def commit() -> str:
    out = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=False
    )
    return out.stdout.strip() or "?"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1234)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    from tools.catalogo import Catalog

    (WORK / "listas").mkdir(parents=True, exist_ok=True)
    shutil.copytree(WORK031 / "medida", WORK / "medida", dirs_exist_ok=True)
    gnhk = [i for i in json.loads(R1_LIST.read_text("utf-8")) if i["id"].startswith("gnhk:")]
    model = json.loads(Path("D:/Leitorum-DI/modelos/emuru/MODEL.json").read_text("utf-8"))
    revision = model["repos"]["emuru"]["revision"]
    render = json.loads((WORK / "render.json").read_text("utf-8"))
    suffix = "" if args.seed == 1234 else f"-s{args.seed}"
    report = {"gnhk": len(gnhk), "runs": {}}
    cat = Catalog()
    try:
        for cond in ("E1", "F1"):
            generated = json.loads((WORK / f"linhas-{cond}.json").read_text("utf-8"))
            items = generated + gnhk
            name = f"{cond}{suffix}"
            (WORK / "listas" / f"{name}.json").write_text(
                json.dumps(items, ensure_ascii=False), "utf-8"
            )
            maker = (
                f"Emuru (blowing-up-groundhogs/emuru@{revision[:12]}, estilos GNHK de treino"
                " 384-768 px, teto por frase, ate 3 tentativas)"
                if cond == "E1"
                else "fontes OFL do EXP-031P"
            )
            notes = (
                f"EXP-056 {name}: {len(gnhk)} linhas GNHK da lista R1 + {len(generated)} geradas"
                f" ({maker}; frases de Dom Casmurro, semente exp-056; degradação do synth.py;"
                f" N={render['N']}, filtro do E1 CER do C0 > 0,80 ou sem parada:"
                f" {render['falhas_do_gerador']})"
            )
            report["runs"][name] = cat.start_run(
                "experimento",
                item_ids=[i["id"] for i in gnhk],
                recipe=RECIPE.format(cond=cond, seed=args.seed),
                commit=commit(),
                seed=args.seed,
                notes=notes,
            )
            report[name] = len(items)
    finally:
        cat.close()
    (WORK / f"preparo{suffix}.json").write_text(json.dumps(report, indent=1), "utf-8")
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
