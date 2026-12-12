"""EXP-062, T002 — congela as duas validações dos EXP-057 a 061 num manifesto com ids e SHA-256 das
imagens (sem imagem nem texto): BRESSAY val 500 (sorteio ``exp-057``) e GNHK val 500 (EXP-059).

Confere que os ids são os mesmos das probabilidades do EXP-059 e que nenhuma imagem coincide com os
testes congelados (BRESSAY 2.000, GNHK 1.918, autor 62). Grava ``splits/validacao-v1.json``.

Uso: ``python congelar.py``
"""

from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DI_MAIN = Path("C:/Users/User/caderno/document-intelligence")
VAL = DI_MAIN / "dataset/processed/exp-014/val.json"
GNHK_VAL = Path("D:/Leitorum-DI/trabalho/exp-059/validacao-gnhk.json")
PROBS = Path("D:/Leitorum-DI/trabalho/exp-059/probs")
MEASURE = Path("D:/Leitorum-DI/trabalho/exp-031p/medida")
AUTHOR = Path("D:/Leitorum-DI/trabalho/exp-052/A2/autor.json")
OUT = ROOT / "splits" / "validacao-v1.json"
VAL_SIZE, VAL_SEED = 500, "exp-057"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bressay_val() -> list[dict]:
    val = json.loads(VAL.read_text("utf-8"))
    picks = sorted(random.Random(VAL_SEED).sample(range(len(val)), VAL_SIZE))
    return [{**val[i], "image": str(DI_MAIN / val[i]["image"])} for i in picks]


def entries(items: list[dict]) -> list[dict]:
    return [{"id": item["id"], "sha256": sha256(Path(item["image"]))} for item in items]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sets = {
        "bressay_val": entries(bressay_val()),
        "gnhk_val": entries(json.loads(GNHK_VAL.read_text("utf-8"))),
    }
    for name, probs_name in (("bressay_val", "validacao"), ("gnhk_val", "validacao_gnhk")):
        ids = [row["id"] for row in json.loads((PROBS / f"{probs_name}.json").read_text("utf-8"))]
        if ids != [e["id"] for e in sets[name]]:
            raise SystemExit(f"{name}: ids diferentes das probabilidades do EXP-059")
    tests = [
        *json.loads((MEASURE / "bressay.json").read_text("utf-8")),
        *json.loads((MEASURE / "gnhk.json").read_text("utf-8")),
        *json.loads(AUTHOR.read_text("utf-8")),
    ]
    test_hashes = {sha256(Path(item["image"])) for item in tests}
    overlap = sum(e["sha256"] in test_hashes for s in sets.values() for e in s)
    if overlap:
        raise SystemExit(f"{overlap} imagens da validação estão nos testes congelados")
    manifest = {
        "versao": 1,
        "criado_em": "2026-12-11",
        "origem": "EXP-062 (validações usadas nos EXP-057 a 061)",
        "regra": "não muda; versão nova se precisar mudar. Só ids e SHA-256; imagens no D:.",
        "linhas": {name: len(s) for name, s in sets.items()},
        "testes_conferidos": {"imagens": len(test_hashes), "sobreposicao": overlap},
        "conjuntos": sets,
    }
    OUT.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: manifest[k] for k in ("linhas", "testes_conferidos")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
