"""EXP-062 — fontes e amostra: lê o levantamento (``ia-explora.json`` e ``commons-pt.json``),
classifica a licença de cada item, registra as fontes e as páginas sorteadas no catálogo e grava
``fontes.json`` (só números e licenças) e ``amostra.json`` (ids e SHA-256).

* Internet Archive: itens em português, de 1900 em diante, com termo de manuscrito no assunto ou no
  título e licença no próprio item; uma página sorteada de cada um de 30 itens sorteados.
* Wikimedia Commons: arquivos das árvores portuguesas e brasileiras de manuscritos, cartas e
  autógrafos, de 1900 em diante, com licença no próprio arquivo; 30 arquivos sorteados (miniatura
  de 2.000 px de largura).

Só fontes ``APPROVED`` com mais de 100 páginas no escopo são amostradas. Teto de 2 GB. Ambiente do
subprojeto (stdlib + catálogo).

Uso: ``python amostrar.py``
"""

from __future__ import annotations

import importlib.util
import json
import random
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools.catalogo.catalog import Catalog  # noqa: E402

WORK = Path("D:/Leitorum-DI/trabalho/exp-062")
UA = "LeitorumDI-sampler/0.1 (non-commercial research; local handwriting recognition)"
PAGES, MIN_SCOPE, MAX_BYTES, SEED = 30, 100, 2 * 1024**3, "exp-062"
COMMONS = "https://commons.wikimedia.org/w/api.php"


def _regras():
    spec = importlib.util.spec_from_file_location("e062_regras", HERE / "regras.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


regras = _regras()


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                data = response.read()
            time.sleep(3.0)
            return data
        except urllib.error.HTTPError as error:
            if error.code not in (429, 503) or attempt == 4:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 60))
    raise RuntimeError("inalcançável")


def first(value):
    return value[0] if isinstance(value, list) and value else value


def ia_items() -> list[dict]:
    out = []
    for doc in json.loads((WORK / "ia-explora.json").read_text("utf-8")):
        status, label = regras.classify_license(doc.get("licenseurl"), on_item=True)
        out.append(
            {
                "id": doc["identifier"],
                "situacao": status,
                "licenca": label,
                "licenca_url": doc.get("licenseurl"),
                "paginas": int(doc.get("imagecount") or 0),
                "autor": first(doc.get("creator")),
            }
        )
    return out


def commons_items() -> list[dict]:
    out = []
    for doc in json.loads((WORK / "commons-pt.json").read_text("utf-8")):
        if not doc["year"] or doc["year"] < 1900:
            continue
        if not (doc["mime"] or "").startswith(("image/", "application/pdf")):
            continue
        status, label = regras.classify_license(doc["lic"] or doc["url"], on_item=True)
        out.append(
            {
                "id": doc["title"],
                "situacao": status,
                "licenca": label,
                "licenca_url": doc["url"],
                "paginas": 1,
                "autor": doc["artist"] or None,
            }
        )
    return out


def summary(name: str, items: list[dict]) -> dict:
    approved = [i for i in items if i["situacao"] == regras.APPROVED and i["paginas"] > 0]
    labels: dict[str, int] = {}
    for item in items:
        labels[item["licenca"]] = labels.get(item["licenca"], 0) + 1
    return {
        "nome": name,
        "itens": len(items),
        "itens_approved": len(approved),
        "paginas_no_escopo": sum(i["paginas"] for i in approved),
        "pessoas_metadados": regras.min_people([i["autor"] for i in approved], len(approved)),
        "licencas": labels,
    }


def ia_url(item: dict, rng: random.Random) -> str:
    return f"https://archive.org/download/{item['id']}/page/n{rng.randrange(item['paginas'])}.jpg"


def commons_url(item: dict, rng: random.Random) -> str:
    query = {
        "action": "query",
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 2000,
        "titles": item["id"],
        "format": "json",
        "formatversion": 2,
    }
    data = json.loads(fetch(f"{COMMONS}?{urllib.parse.urlencode(query)}"))
    info = data["query"]["pages"][0]["imageinfo"][0]
    return info.get("thumburl") or info["url"]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sources = {
        "ia-pt-1900": (
            "Internet Archive — português, 1900+, termo de manuscrito",
            ia_items,
            ia_url,
        ),
        "commons-pt-1900": ("Wikimedia Commons — árvores pt/br, 1900+", commons_items, commons_url),
    }
    catalog = Catalog()
    report, sample, used = {}, [], 0
    for source_id, (name, load, url_of) in sources.items():
        items = load()
        report[source_id] = summary(name, items)
        catalog.add_source(
            f"exp062-{source_id}",
            name=name,
            url="https://archive.org" if source_id.startswith("ia") else COMMONS,
            license="por item",
            conditions=["licença no item", "EXP-062"],
            status="APPROVED",
            access="API pública",
            notes="EXP-062: só itens com licença no item que conta; o resto fica PENDING_REVIEW",
        )
        approved = [i for i in items if i["situacao"] == regras.APPROVED and i["paginas"] > 0]
        if report[source_id]["paginas_no_escopo"] <= MIN_SCOPE:
            report[source_id]["amostra"] = "não amostrada (≤ 100 páginas no escopo)"
            continue
        rng = random.Random(f"{SEED}:{source_id}")
        picks = rng.sample(approved, min(PAGES, len(approved)))
        for item in picks:
            url = url_of(item, rng)
            data = fetch(url)
            used += len(data)
            if used > MAX_BYTES:
                raise SystemExit("teto de 2 GB da amostra")
            result = catalog.ingest_page(
                f"exp062-{source_id}",
                item["id"],
                image=data,
                license=item["licenca"],
                status=item["situacao"],
                url=url,
            )
            sample.append({"fonte": source_id, "item": result.item_id, "sha256": result.sha256})
            print(source_id, len(sample), result.reason or "ok", result.stored, flush=True)
        report[source_id]["amostra"] = len(picks)
    catalog.close()
    (WORK / "fontes.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), "utf-8")
    (WORK / "amostra.json").write_text(json.dumps(sample, indent=1), "utf-8")
    print(json.dumps({k: {x: v[x] for x in v if x != "licencas"} for k, v in report.items()}))
    print("bytes", used)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
