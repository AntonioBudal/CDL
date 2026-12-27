"""Feature 140 do Leitorum: compara leituras de páginas gravadas pelo ``medir_motor.py``. Só
números.

* ``iguais <a.json> <b.json>`` (SC-002): linhas com texto, confiança ou caixa diferente.
* ``exp022 <antes.json> <depois.json>`` (SC-005): erro por caractere das 15 fotos do EXP-022,
  sem correção lexical. A foto é ligada à página pela leitura nova, e a ligação tem de ser
  um-a-um.

Ambiente do subprojeto.
"""

from __future__ import annotations

import json
import sys
from itertools import zip_longest
from pathlib import Path

DATA = Path("C:/Users/User/caderno/document-intelligence/dataset/processed")
PREFIX = 300  # letras do começo da página que bastam para ligar a foto a ela
FIELDS = ("text", "confidence", "bbox")


def differences(a: dict, b: dict) -> tuple[int, int]:
    """Total de linhas e quantas diferem; as páginas têm de ser as mesmas."""
    if a.keys() != b.keys():
        raise ValueError("páginas diferentes")
    total = different = 0
    for page in a:
        for x, y in zip_longest(a[page]["lines"], b[page]["lines"]):
            total += 1
            different += not x or not y or any(x[f] != y[f] for f in FIELDS)
    return total, different


def assign(costs: dict[str, dict[str, float]]) -> dict[str, str]:
    mapping = {photo: min(row, key=row.get) for photo, row in costs.items()}
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("associação foto → página não é um-a-um")
    return mapping


def exp022(before: dict, after: dict) -> dict:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "EXP-022" / "harness"))
    from evaluate import levenshtein_distance, page_metrics, page_text

    chosen = json.loads((DATA / "exp-022/paginas.json").read_text("utf-8"))["pages"]
    refs = json.loads((DATA / "exp-017/test-bressay-refs.json").read_text("utf-8"))["refs"]
    refs = {page: refs[page] for page in chosen}
    text = {
        name: {
            photo: "\n".join(ln["text"] for ln in page["lines"]) for photo, page in reads.items()
        }
        for name, reads in (("antes", before), ("depois", after))
    }
    mapping = assign({
        photo: {
            page: levenshtein_distance(page_text(ref)[:PREFIX], page_text(hyp)[:PREFIX])
            for page, ref in refs.items()
        }
        for photo, hyp in text["depois"].items()
    })  # fmt: skip
    out = {}
    for name, pages in text.items():
        by_page = {mapping[photo]: hyp for photo, hyp in pages.items()}
        cer = [
            levenshtein_distance(page_text(refs[p]), page_text(h)) / len(page_text(refs[p]))
            for p, h in by_page.items()
        ]
        metrics = page_metrics(refs, by_page)
        out[name] = {
            "paginas": len(cer),
            "cer_micro": round(metrics["cer_micro"], 4),
            "wer_micro": round(metrics["wer_micro"], 4) if "wer_micro" in metrics else None,
            "por_pagina": [round(c, 3) for c in cer],
        }
    pairs = zip(out["antes"]["por_pagina"], out["depois"]["por_pagina"], strict=True)
    out["paginas_melhores"] = sum(new < old for old, new in pairs)
    return out


def main() -> int:
    mode, first, second = sys.argv[1:]
    a, b = (json.loads(Path(p).read_text("utf-8")) for p in (first, second))
    if mode == "iguais":
        total, different = differences(a, b)
        print(json.dumps({"linhas": total, "diferentes": different}))
    else:
        print(json.dumps(exp022(a, b), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
