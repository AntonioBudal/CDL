"""EXP-059 — texto em domínio público do Wikisource, pela mesma API e do mesmo jeito do EXP-057:
20 páginas aleatórias por requisição, 3 s entre requisições, respeitando o ``Retry-After``.

* ``python corpus_pd.py EN``: ``en.wikisource.org``; guarda só as páginas marcadas como domínio
  público (predefinição ou categoria, na página ou na obra-mãe), até 5 milhões de caracteres, em
  ``corpus/ENPD.jsonl`` com título, revisão, marcas de licença e SHA-256. Retomável.
* ``python corpus_pd.py L1``: busca as categorias das páginas do L1 do EXP-057 (e das obras-mãe) e
  grava ``corpus/L1-categorias.json``; o PTPD é o L1 só com as páginas em domínio público.

Ambiente do subprojeto (stdlib).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP057 = HERE.parents[1] / "EXP-057-modelo-de-lingua-na-decodificacao" / "harness"
WORK = Path("D:/Leitorum-DI/trabalho/exp-059")
L1 = Path("D:/Leitorum-DI/trabalho/exp-057/corpus/L1.jsonl")
APIS = {"EN": "https://en.wikisource.org/w/api.php", "L1": "https://pt.wikisource.org/w/api.php"}
TARGET_CHARS = 5_000_000
PAUSE_S = 3.0
# a licença do Wikisource vem em predefinições (pt: "DP-1", "DP-2"…; en: "PD-old", "PD-US"…) e às
# vezes em categorias; "Not-PD-…" não casa porque o nome tem de começar por PD/DP
PD = re.compile(
    r"^(category|categoria|template|predefinição):\s*"
    r"((pd|dp)([-_/ ]|\d|$)|.*(public domain|domínio público))",
    re.I,
)


def _load_corpus057():
    spec = importlib.util.spec_from_file_location("exp057_corpus", EXP057 / "corpus.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def is_public_domain(categories) -> bool:
    return any(PD.match(c) for c in categories)


def license_categories(categories) -> list[str]:
    return sorted(c for c in categories if PD.match(c))


def parent(title: str) -> str | None:
    return title.rsplit("/", 1)[0] if "/" in title else None


class Client:
    def __init__(self, api: str):
        self.api = api
        self.c057 = _load_corpus057()

    def get(self, params: dict) -> dict:
        data = self.c057._get(self.api, params)
        time.sleep(PAUSE_S)
        return data

    def query(self, params: dict) -> dict[str, dict]:
        """Uma consulta com todas as continuações; junta as páginas pelo título."""
        pages: dict[str, dict] = {}
        cont: dict = {}
        first = True
        while True:
            data = self.get({**params, **cont})
            for page in data.get("query", {}).get("pages", []):
                if not first and page["title"] not in pages:
                    continue  # o lote é o da primeira resposta; as voltas seguintes só completam
                entry = pages.setdefault(
                    page["title"], {"title": page["title"], "categories": [], "text": ""}
                )
                entry["categories"] += [c["title"] for c in page.get("categories", [])]
                entry["categories"] += [t["title"] for t in page.get("templates", [])]
                if page.get("extract"):
                    entry["text"] = page["extract"]
                if page.get("revisions"):
                    entry["revid"] = page["revisions"][0].get("revid")
            first = False
            cont = data.get("continue", {})
            # só a continuação do sorteio (próximo lote) sobrou: este lote está completo
            if not set(cont) - {"continue", "grncontinue"}:
                return pages

    def categories_of(self, titles) -> dict[str, list[str]]:
        out: dict[str, list[str]] = {}
        titles = sorted(set(titles))
        for i in range(0, len(titles), 50):
            chunk = titles[i : i + 50]
            pages = self.query(
                {
                    "action": "query",
                    "titles": "|".join(chunk),
                    "prop": "categories|templates",
                    "cllimit": "max",
                    "tlnamespace": 10,
                    "tllimit": "max",
                }
            )
            for title, page in pages.items():
                out[title] = page["categories"]
        return out


def _random_batch(client: Client) -> list[dict]:
    pages = client.query(
        {
            "action": "query",
            "generator": "random",
            "grnnamespace": 0,
            "grnlimit": 20,
            "prop": "extracts|revisions|categories|templates",
            "explaintext": 1,
            "exintro": 1,
            "exlimit": 20,
            "rvprop": "ids",
            "cllimit": "max",
            "tlnamespace": 10,
            "tllimit": "max",
        }
    )
    return list(pages.values())


def fetch_en() -> None:
    client = Client(APIS["EN"])
    out = WORK / "corpus" / "ENPD.jsonl"
    stats_path = WORK / "corpus" / "ENPD-contagem.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    seen, chars = set(), 0
    if out.is_file():
        for line in out.read_text("utf-8").splitlines():
            page = json.loads(line)
            seen.add(page["title"])
            chars += page["chars"]
    stats = json.loads(stats_path.read_text("utf-8")) if stats_path.is_file() else {}
    for key in ("sorteadas", "sem_texto", "pd_na_pagina", "pd_na_obra", "sem_pd"):
        stats.setdefault(key, 0)
    failures = 0
    with out.open("a", encoding="utf-8") as handle:
        while chars < TARGET_CHARS:
            try:
                pages = _random_batch(client)
                failures = 0
            except Exception as error:  # noqa: BLE001 — rede: espera e tenta de novo
                failures += 1
                print(f"falha {failures}: {type(error).__name__} {getattr(error, 'code', '')}")
                if failures >= 10:
                    print("10 falhas seguidas: parando onde está", flush=True)
                    break
                time.sleep(30)
                continue
            fresh = [p for p in pages if p["title"] not in seen]
            seen.update(p["title"] for p in fresh)
            stats["sorteadas"] += len(fresh)
            with_text = []
            for page in fresh:
                lines = client.c057.clean_text(page["text"])
                page["clean"] = "\n".join(lines)
                if page["clean"]:
                    with_text.append(page)
                else:
                    stats["sem_texto"] += 1
            parents = {
                parent(p["title"]) for p in with_text if not is_public_domain(p["categories"])
            }
            parents.discard(None)
            parent_cats = client.categories_of(parents) if parents else {}
            for page in with_text:
                cats = license_categories(page["categories"])
                where = "pd_na_pagina"
                if not cats:
                    cats = license_categories(parent_cats.get(parent(page["title"]) or "", []))
                    where = "pd_na_obra"
                if not cats:
                    stats["sem_pd"] += 1
                    continue
                stats[where] += 1
                text = page["clean"]
                record = {
                    "title": page["title"],
                    "revid": page.get("revid"),
                    "licenca": cats,
                    "onde": where,
                    "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    "chars": len(text),
                    "text": text,
                }
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                handle.flush()
                chars += len(text)
            stats["caracteres"] = chars
            stats_path.write_text(json.dumps(stats, indent=1), "utf-8")
            print("EN", json.dumps(stats), flush=True)


def fetch_l1_categories() -> None:
    client = Client(APIS["L1"])
    titles = [json.loads(line)["title"] for line in L1.read_text("utf-8").splitlines()]
    own = client.categories_of(titles)
    parents = {parent(t) for t in titles if not is_public_domain(own.get(t, []))}
    parents.discard(None)
    parent_cats = client.categories_of(parents) if parents else {}
    result = {}
    for title in titles:
        cats = license_categories(own.get(title, []))
        where = "pagina"
        if not cats:
            cats = license_categories(parent_cats.get(parent(title) or "", []))
            where = "obra"
        result[title] = {"licenca": cats, "onde": where if cats else None}
    out = WORK / "corpus" / "L1-categorias.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), "utf-8")
    kept = sum(1 for r in result.values() if r["licenca"])
    print("L1", json.dumps({"paginas": len(result), "dominio_publico": kept}), flush=True)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    name = (argv or sys.argv[1:])[0]
    if name == "EN":
        fetch_en()
    elif name == "L1":
        fetch_l1_categories()
    else:
        raise SystemExit("corpus_pd: EN ou L1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
