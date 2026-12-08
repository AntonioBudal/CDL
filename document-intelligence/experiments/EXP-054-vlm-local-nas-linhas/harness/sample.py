"""EXP-054 — amostras da medida: as 62 linhas do autor no recorte A2 (EXP-052) e 300 linhas fixas do
BRESSAY e do GNHK da medida do EXP-031P (semente ``exp-054``). Grava só listas de ids, caminhos e
referências, fora do Git. Ambiente do subprojeto (stdlib).

Uso: ``python sample.py``
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-054")
MEDIDA031 = Path("D:/Leitorum-DI/trabalho/exp-031p/medida")
AUTHOR_A2 = Path("D:/Leitorum-DI/trabalho/exp-052/A2/autor.json")
SEED, N = "exp-054", 300


def sample_items(items: list[dict], n: int, seed: str) -> list[dict]:
    """``n`` itens sorteados com ``random.Random(seed)``, sem repetir, na ordem original."""
    if n >= len(items):
        return list(items)
    picked = sorted(random.Random(seed).sample(range(len(items)), n))
    return [items[i] for i in picked]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    out = WORK / "medida"
    out.mkdir(parents=True, exist_ok=True)
    sets = {"autor": json.loads(AUTHOR_A2.read_text("utf-8"))}
    for name in ("bressay", "gnhk"):
        items = json.loads((MEDIDA031 / f"{name}.json").read_text("utf-8"))
        sets[name] = sample_items(items, N, f"{SEED}-{name}")
    for name, items in sets.items():
        (out / f"{name}.json").write_text(json.dumps(items, ensure_ascii=False), "utf-8")
    print(json.dumps({name: len(items) for name, items in sets.items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
