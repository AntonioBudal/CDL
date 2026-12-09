"""EXP-057 — corpus de texto para o modelo de língua, por API pública, uma requisição a cada 3 s,
20 páginas aleatórias do espaço principal por requisição, com o texto até o primeiro título de seção
(``prop=extracts&exintro``):

* L1: ``pt.wikisource.org``, domínio público;
* L2: ``pt.wikipedia.org``, CC BY-SA 4.0.

(A primeira versão pedia uma página por vez e caiu no limite de taxa da Wikimedia: HTTP 429.)

Retomável: cada página vai para ``corpus/{L1,L2}.jsonl`` com título, revisão, SHA-256 e o texto
limpo (fora do Git, no D:). Para em 5 milhões de caracteres por corpus. Ambiente do subprojeto
(stdlib).

Uso: ``python corpus.py L1`` ou ``python corpus.py L2``
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-057")
UA = "LeitorumDI-sampler/0.1 (non-commercial research; local handwriting recognition)"
APIS = {
    "L1": "https://pt.wikisource.org/w/api.php",
    "L2": "https://pt.wikipedia.org/w/api.php",
}
TARGET_CHARS = 5_000_000
MIN_LINE = 20
PAUSE_S = 3.0


def clean_text(text: str) -> list[str]:
    """NFC, espaços colapsados; fora as linhas curtas e os títulos de seção (``== … ==``)."""
    lines = []
    for raw in unicodedata.normalize("NFC", text).splitlines():
        line = " ".join(raw.split())
        if len(line) < MIN_LINE or line.startswith("="):
            continue
        lines.append(line)
    return lines


def needles(lines) -> list[str]:
    """As linhas de medida longas o bastante para identificar uma página contaminada."""
    out = []
    for line in lines:
        text = " ".join(unicodedata.normalize("NFC", line).split())
        if len(text) >= MIN_LINE:
            out.append(text)
    return out


def contaminated(text: str, needle_list) -> bool:
    return any(needle in text for needle in needle_list)


def _get(api: str, params: dict) -> dict:
    url = f"{api}?{urllib.parse.urlencode({**params, 'format': 'json', 'formatversion': 2})}"
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            # limite de taxa ou servidor ocupado: espera o que o servidor pedir e tenta de novo
            if error.code not in (429, 503) or attempt == 4:
                raise
            wait = int(error.headers.get("Retry-After") or 60)
            print(f"HTTP {error.code}: esperando {wait} s", flush=True)
            time.sleep(wait)
    raise RuntimeError("inalcançável")


def fetch(name: str) -> list[dict]:
    """20 páginas aleatórias, cada uma com o texto e a revisão."""
    data = _get(
        APIS[name],
        {
            "action": "query",
            "generator": "random",
            "grnnamespace": 0,
            "grnlimit": 20,
            "prop": "extracts|revisions",
            "explaintext": 1,
            "exintro": 1,
            "exlimit": 20,
            "rvprop": "ids",
        },
    )
    pages = []
    for page in data.get("query", {}).get("pages", []):
        revisions = page.get("revisions") or [{}]
        pages.append(
            {
                "title": page["title"],
                "revid": revisions[0].get("revid"),
                "text": page.get("extract", ""),
            }
        )
    return pages


def main(argv: list[str] | None = None) -> int:
    name = (argv or sys.argv[1:])[0]
    if name not in APIS:
        raise SystemExit("corpus: L1 ou L2")
    sys.stdout.reconfigure(encoding="utf-8")
    out = WORK / "corpus" / f"{name}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    seen, chars = set(), 0
    if out.is_file():
        for line in out.read_text("utf-8").splitlines():
            page = json.loads(line)
            seen.add(page["title"])
            chars += page["chars"]
    failures = 0
    with out.open("a", encoding="utf-8") as handle:
        while chars < TARGET_CHARS:
            try:
                pages = fetch(name)
                failures = 0
            except Exception as error:  # noqa: BLE001 — rede: espera e tenta de novo
                failures += 1
                code = getattr(error, "code", "")
                print(f"falha {failures}: {type(error).__name__} {code}", flush=True)
                if failures >= 10:
                    print("10 falhas seguidas: parando onde está", flush=True)
                    break
                time.sleep(30)
                continue
            for page in pages:
                if page["title"] in seen:
                    continue
                seen.add(page["title"])
                lines = clean_text(page["text"])
                text = "\n".join(lines)
                if not text:
                    continue
                record = {
                    "title": page["title"],
                    "revid": page["revid"],
                    "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    "chars": len(text),
                    "text": text,
                }
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                handle.flush()
                chars += len(text)
            print(f"{name}: {len(seen)} páginas, {chars} caracteres", flush=True)
            time.sleep(PAUSE_S)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
