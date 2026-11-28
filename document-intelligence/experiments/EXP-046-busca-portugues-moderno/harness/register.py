"""EXP-046 — registra no catálogo as fontes da lista curta, com a situação proposta e a cópia dos
termos guardada na amostra. Só a fonte: nenhuma linha entra aqui (as linhas ficam para o
experimento seguinte). Ambiente do subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso: ``python register.py``
"""

from __future__ import annotations

import sys
from pathlib import Path

from tools.catalogo import Catalog

ROOT = Path("D:/Leitorum-DI/amostras/exp-046")

SOURCES = {
    "ldod-uc": {
        "name": "Arquivo LdoD — Livro do Desassossego (CLP, Universidade de Coimbra)",
        "url": "https://ldod.uc.pt/",
        "license": "CC-BY-NC-4.0",
        "conditions": ["atribuicao", "nao_comercial"],
        "status": "APPROVED",
        "access": "web",
        "terms_url": "https://ldod.uc.pt/about/copyright",
        "notes": (
            "EXP-046: APPROVED condicional pela regra NC da estratégia v2 (sem anúncio, "
            "cobrança ou venda). Vale para os itens do arquivo (fac-símiles e transcrições "
            "novas); as quatro edições críticas ficam fora. Uma pessoa só (Fernando Pessoa); "
            "documentos marcados como manuscrito têm páginas datilografadas."
        ),
        "terms_file": "ldod/termos.html",
    },
    "fly-clul": {
        "name": "FLY — Cartas Esquecidas 1900-1974 (CLUL, Universidade de Lisboa)",
        "url": "http://fly.clul.ul.pt/",
        "license": "CC-BY-NC-ND-3.0",
        "conditions": ["atribuicao", "nao_comercial", "sem_derivados"],
        "status": "PENDING_REVIEW",
        "access": "download",
        "terms_url": "http://fly.clul.ul.pt/index.php",
        "notes": (
            "EXP-046: ND é incerto para treino (estratégia v2, §3) → PENDING_REVIEW, só metadados. "
            "351 cartas públicas (807 páginas); 126 com uma imagem por página transcrita. "
            "Pergunta de licença ao CLUL fica com o usuário."
        ),
        "terms_file": "fly/termos.html",
    },
}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    cat = Catalog()
    try:
        for source_id, spec in SOURCES.items():
            fields = dict(spec)
            terms = (ROOT / fields.pop("terms_file")).read_bytes()
            cat.add_source(source_id, terms=terms, **fields)
            print(source_id, cat.source(source_id)["status"])
        cat.flush()
    finally:
        cat.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
