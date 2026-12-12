"""EXP-062 — triagem das páginas sorteadas com o motor do Leitorum (detector e leitor do site, sem o
modelo de língua, que não muda a confiança): linhas detectadas e linhas úteis por página, com a
regra de página impressa. Grava ``triagem.json`` só com números. Ambiente do motor.

Uso: ``<motor>/.venv/Scripts/python.exe triar.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MOTOR = ROOT.parent / "caderno-leitura-0.1" / "motor"
sys.path.insert(0, str(MOTOR))
sys.path.insert(0, str(ROOT))
from leitorum_motor.pipeline import PagePipeline, load_config  # noqa: E402

WORK = Path("D:/Leitorum-DI/trabalho/exp-062")


def _regras():
    spec = importlib.util.spec_from_file_location("e062_regras", HERE / "regras.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    from tools.catalogo.catalog import Catalog

    sys.stdout.reconfigure(encoding="utf-8")
    regras = _regras()
    limit = json.loads((WORK / "impresso.json").read_text("utf-8"))["percentis"]["0.05"]
    config = load_config(MOTOR / "config.json")
    config.pop("language_model", None)
    pipeline = PagePipeline(config)
    catalog = Catalog()
    out_path = WORK / "triagem.json"
    done = json.loads(out_path.read_text("utf-8")) if out_path.is_file() else {"paginas": []}
    seen = {p["item"] for p in done["paginas"]}
    done["limite_pagina"] = limit
    for entry in json.loads((WORK / "amostra.json").read_text("utf-8")):
        if entry["item"] in seen or not entry["sha256"]:
            continue
        path = catalog.file_path(entry["sha256"])
        with tempfile.TemporaryDirectory() as tmp:  # o motor lê pelo caminho, com a extensão
            local = Path(tmp) / "pagina.jpg"
            local.write_bytes(path.read_bytes())
            lines = pipeline.read(local)["lines"]
        confidences = [ln["confidence"] for ln in lines]
        done["paginas"].append(
            {
                "fonte": entry["fonte"],
                "item": entry["item"],
                "linhas": len(lines),
                "uteis": regras.useful_on_page(lines, limit),
                "impressa": regras.printed_page(confidences, limit),
            }
        )
        out_path.write_text(json.dumps(done, indent=1), "utf-8")
        print(json.dumps(done["paginas"][-1]), flush=True)
    catalog.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
