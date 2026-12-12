"""EXP-062 — estimativas por fonte e o portão G1–G3. Só números, licenças e nomes de fontes.

Uso: ``python decide.py``
"""

from __future__ import annotations

import importlib.util
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools.catalogo.catalog import Catalog  # noqa: E402

WORK = Path("D:/Leitorum-DI/trabalho/exp-062")
OUT = HERE.parent / "resultados.json"


def _regras():
    spec = importlib.util.spec_from_file_location("e062_regras", HERE / "regras.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    regras = _regras()
    fontes = json.loads((WORK / "fontes.json").read_text("utf-8"))
    triage = json.loads((WORK / "triagem.json").read_text("utf-8"))
    sample = {e["item"]: e for e in json.loads((WORK / "amostra.json").read_text("utf-8"))}
    catalog = Catalog()
    sources = []
    for source_id, info in fontes.items():
        pages = [p for p in triage["paginas"] if p["fonte"] == source_id]
        useful = [p["uteis"] for p in pages]
        sizes = [
            catalog.file_path(sample[p["item"]]["sha256"]).stat().st_size
            for p in pages
            if sample[p["item"]]["sha256"]
        ]
        scope = info["paginas_no_escopo"]
        est = regras.estimate(useful, scope)
        with_useful = sum(u > 0 for u in useful) / len(useful) if useful else 0.0
        sources.append(
            {
                "nome": source_id,
                "situacao": regras.APPROVED,
                "paginas_no_escopo": scope,
                "paginas_amostradas": len(pages),
                "impressas": sum(p["impressa"] for p in pages),
                "linhas_detectadas_media": round(statistics.fmean(p["linhas"] for p in pages), 1)
                if pages
                else 0.0,
                "uteis_por_pagina_media": round(statistics.fmean(useful), 2) if useful else 0.0,
                "fracao_paginas_com_uteis": round(with_useful, 3),
                "aproveitamento": round(sum(useful) / max(1, sum(p["linhas"] for p in pages)), 3),
                **est,
                "pessoas_metadados": info["pessoas_metadados"],
                "pessoas": regras.people_in_use(info["pessoas_metadados"], with_useful),
                "gb": round(scope * statistics.fmean(sizes) / 1e9, 2) if sizes else 0.0,
                "licencas": info["licencas"],
            }
        )
    catalog.close()
    result = {
        "experimento": "EXP-062",
        "nota": "só números, licenças e nomes de fontes; sem imagem nem texto",
        "limite_pagina_impressa": triage["limite_pagina"],
        "limite_linha_spec": json.loads((WORK / "limite.json").read_text("utf-8")),
        "impresso_sintetico": json.loads((WORK / "impresso.json").read_text("utf-8")),
        "fontes": sources,
        "portao": regras.gate(sources),
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps(result["portao"], ensure_ascii=False))
    for s in sources:
        print(json.dumps({k: s[k] for k in s if k != "licencas"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
