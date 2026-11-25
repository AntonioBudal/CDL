"""EXP-045 — registra a fonte ``gnhk`` (``APPROVED``, CC BY 4.0) com a evidência de licença e ingere
as linhas recortadas por ``gnhk_crop.py`` (só a divisão de treino). Ambiente do subprojeto,
PYTHONPATH no ``document-intelligence/``.

Uso: ``python gnhk_ingest.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

from tools.catalogo import Catalog

_HERE = Path(__file__).resolve()
_COMMON = _HERE.parents[2] / "EXP-043-amostragem-de-fontes/harness/common.py"
_spec = importlib.util.spec_from_file_location("exp043_common", _COMMON)
net = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(net)
_GROUPS = _HERE.parents[2] / "EXP-031P-quais-fontes-ajudam/harness/groups.py"
_spec = importlib.util.spec_from_file_location("exp031p_groups", _GROUPS)
groups = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(groups)

SOURCE = "gnhk"
PAGE = "https://github.com/GoodNotes/GNHK-dataset"
README = "https://raw.githubusercontent.com/GoodNotes/GNHK-dataset/main/README.md"
OUT = Path("D:/Leitorum-DI/trabalho/exp-045/gnhk")
CHARSET = Path("D:/Leitorum-DI/trabalho/exp-031p/charset.json")
EXP007_NOTE = (
    "Licença CC BY 4.0 conforme declarada pelo GNHK, marcada VERIFIED no EXP-007 (2026-10-12)."
)


def terms() -> tuple[str, str]:
    """README do repositório oficial, que declara a licença ("free to download under a CC-BY-4.0
    License"; a API do GitHub dá ``cc-by-4.0``). A página da GoodNotes não traz a licença."""
    try:
        return net.fetch(README), "EXP-045: README do repositório oficial guardado como termos."
    except Exception as error:  # noqa: BLE001 — qualquer falha de rede cai na nota do EXP-007
        failure = type(error).__name__
        return EXP007_NOTE, f"EXP-045: README inacessível ({failure}); {EXP007_NOTE}"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    charset = groups.load_charset(CHARSET)
    records = json.loads((OUT / "linhas.json").read_text(encoding="utf-8"))
    text, notes = terms()
    counts = Counter()
    cat = Catalog()
    try:
        cat.add_source(
            SOURCE,
            name="GoodNotes Handwriting Kollection (GNHK)",
            url=PAGE,
            license="CC-BY-4.0",
            conditions=["atribuicao"],
            status="APPROVED",
            access="download",
            terms=text,
            terms_url=README,
            notes=notes,
        )
        for k, record in enumerate(records, 1):
            if not groups.valid_text(record["text"], charset):
                counts["fora_do_dicionario"] += 1
                continue
            result = cat.ingest_line(
                SOURCE,
                record["key"],
                image=Path(record["image"]).read_bytes(),
                text=record["text"],
                url=f"{PAGE}#train_data.zip/{record['photo']}",
                script="manuscript",
                split="train",
                language="en",
                writer=record["photo"],
                acquired_via="exp-045",
            )
            counts["aceita"] += 1
            counts["added"] += result.created
            if k % 1000 == 0:
                cat.flush()
                print(f"{k}/{len(records)} linhas", flush=True)
        cat.flush()
    finally:
        cat.close()
    summary = {"linhas": len(records), **counts, "termos": notes}
    (OUT / "ingestao.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
