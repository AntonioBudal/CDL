"""EXP-060 — páginas novas do Wikisource em português, em domínio público, fora do L1 do EXP-057.

O mesmo método do ``fetch_en`` do EXP-059: páginas aleatórias do espaço principal, 20 por
requisição, 3 s entre requisições, ``Retry-After`` respeitado, ``User-Agent`` genérico. Ficam só as
páginas com texto e com marca de domínio público (predefinição ou categoria) na página ou na
obra-mãe. Grava ``D:/Leitorum-DI/trabalho/exp-060/corpus/PTNOVO.jsonl`` (título, revisão, marcas de
licença, SHA-256 e texto; fora do Git) e a contagem. Retomável. Ambiente do subprojeto.

Uso: ``python corpus_pt.py``
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-060")
L1 = Path("D:/Leitorum-DI/trabalho/exp-057/corpus/L1.jsonl")
TARGET_CHARS = 5_000_000
HERE = Path(__file__).resolve().parent
PD059 = HERE.parents[1] / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/corpus_pd.py"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pd = _load(PD059, "exp060_corpus_pd")


def select(pages, skip: set[str], parent_cats: dict[str, list[str]], stats: dict) -> list[dict]:
    """Das páginas sorteadas (com ``clean`` já limpo), os registros novos em domínio público.

    ``skip`` são os títulos já vistos (L1 e lotes anteriores); é atualizado aqui.
    """
    records = []
    for page in pages:
        if page["title"] in skip:
            stats["repetidas"] += 1
            continue
        skip.add(page["title"])
        stats["sorteadas"] += 1
        if not page["clean"]:
            stats["sem_texto"] += 1
            continue
        marks, where = pd.license_categories(page["categories"]), "pd_na_pagina"
        if not marks:
            marks = pd.license_categories(parent_cats.get(pd.parent(page["title"]) or "", []))
            where = "pd_na_obra"
        if not marks:
            stats["sem_pd"] += 1
            continue
        stats[where] += 1
        text = page["clean"]
        records.append(
            {
                "title": page["title"],
                "revid": page.get("revid"),
                "licenca": marks,
                "onde": where,
                "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "chars": len(text),
                "text": text,
            }
        )
    return records


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    client = pd.Client(pd.APIS["L1"])
    out = WORK / "corpus" / "PTNOVO.jsonl"
    stats_path = WORK / "corpus" / "PTNOVO-contagem.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    skip = {json.loads(line)["title"] for line in L1.read_text("utf-8").splitlines()}
    chars = 0
    if out.is_file():
        for line in out.read_text("utf-8").splitlines():
            page = json.loads(line)
            skip.add(page["title"])
            chars += page["chars"]
    stats = json.loads(stats_path.read_text("utf-8")) if stats_path.is_file() else {}
    for key in ("sorteadas", "repetidas", "sem_texto", "pd_na_pagina", "pd_na_obra", "sem_pd"):
        stats.setdefault(key, 0)
    failures = 0
    with out.open("a", encoding="utf-8") as handle:
        while chars < TARGET_CHARS:
            try:
                pages = pd._random_batch(client)
                failures = 0
            except Exception as error:  # noqa: BLE001 — rede: espera e tenta de novo
                failures += 1
                print(f"falha {failures}: {type(error).__name__} {getattr(error, 'code', '')}")
                if failures >= 10:
                    print("10 falhas seguidas: parando onde está", flush=True)
                    break
                time.sleep(30)
                continue
            for page in pages:
                page["clean"] = "\n".join(client.c057.clean_text(page["text"]))
            parents = {
                pd.parent(p["title"])
                for p in pages
                if p["clean"]
                and p["title"] not in skip
                and not pd.is_public_domain(p["categories"])
            }
            parents.discard(None)
            parent_cats = client.categories_of(parents) if parents else {}
            for record in select(pages, skip, parent_cats, stats):
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                handle.flush()
                chars += record["chars"]
            stats["caracteres"] = chars
            stats_path.write_text(json.dumps(stats, indent=1), "utf-8")
            print("PT", json.dumps(stats), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
