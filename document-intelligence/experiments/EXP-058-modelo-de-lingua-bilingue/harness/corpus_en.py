"""EXP-058 — corpus EN: introduções de artigos aleatórios da Wikipédia em inglês (CC BY-SA 4.0),
pelo mesmo ``corpus.py`` do EXP-057 (20 páginas por requisição, 3 s entre requisições, respeitando
o ``Retry-After``), retomável em ``D:/Leitorum-DI/trabalho/exp-058/corpus/EN.jsonl`` com título,
revisão e SHA-256 de cada página. Para em 5 milhões de caracteres. Ambiente do subprojeto (stdlib).

Uso: ``python corpus_en.py``
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP057 = HERE.parents[1] / "EXP-057-modelo-de-lingua-na-decodificacao" / "harness"
WORK = Path("D:/Leitorum-DI/trabalho/exp-058")
API = "https://en.wikipedia.org/w/api.php"


def _corpus():
    spec = importlib.util.spec_from_file_location("exp057_corpus", EXP057 / "corpus.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.WORK = WORK
    module.APIS = {"EN": API}
    return module


if __name__ == "__main__":
    raise SystemExit(_corpus().main(["EN"]))
