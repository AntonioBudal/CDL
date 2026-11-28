"""EXP-046 — amostra das fontes da lista curta: imagens de página + linhas da fonte (limpas ou
sujas), com manifesto de procedência. Ambiente do subprojeto (só biblioteca padrão), PYTHONPATH no
``document-intelligence/``.

* ``fly``: 20 páginas sorteadas entre as 801 do pacote XML público; imagem ``/cartas/<id>_<n>.jpg``.
* ``ldod``: os documentos de ``selecao.json`` (sorteados no navegador, com a contagem de páginas
  conferida). O LdoD não envia o certificado intermediário; o download vai pelo PowerShell, que
  completa a cadeia pelo próprio Windows, sem desligar a verificação.

Uso: ``python sample.py fly`` | ``python sample.py ldod``
Saída: ``D:/Leitorum-DI/amostras/exp-046/<fonte>/{paginas,fonte}/`` e ``manifesto.jsonl``.
"""

from __future__ import annotations

import datetime
import hashlib
import importlib.util
import json
import random
import re
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

_HERE = Path(__file__).resolve()
_spec = importlib.util.spec_from_file_location("exp046_sources", _HERE.parent / "sources.py")
sources = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sources)

ROOT = Path("D:/Leitorum-DI/amostras/exp-046")
UA = "LeitorumDI-research/0.1 (non-commercial HTR data survey)"
PAGES = 20
FLY = "http://fly.clul.ul.pt"
LDOD = "https://ldod.uc.pt"
TERMS = {
    "fly": (f"{FLY}/index.php", "CC BY-NC-ND 3.0 (rodapé da página inicial)"),
    "ldod": (f"{LDOD}/about/copyright", "CC BY-NC 4.0 (itens do arquivo)"),
}


def fetch_urllib(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()


def fetch_powershell(url: str, target: Path) -> bytes:
    command = (
        f"Invoke-WebRequest -UseBasicParsing -UserAgent '{UA}' -Uri '{url}' "
        f"-OutFile '{target}' -TimeoutSec 120"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", command], check=True)
    return target.read_bytes()


def record(manifest, url: str, path: Path, data: bytes, license_note: str, kind: str) -> None:
    entry = {
        "url": url,
        "arquivo": str(path),
        "tipo": kind,
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "licenca": license_note,
        "data": datetime.date.today().isoformat(),
    }
    manifest.write(json.dumps(entry, ensure_ascii=False) + "\n")


def save_lines(folder: Path, page: str, lines) -> None:
    (folder / f"{page}.json").write_text(
        json.dumps({"page": page, "lines": [list(x) for x in lines]}, ensure_ascii=False), "utf-8"
    )


def sample_fly() -> int:
    base = ROOT / "fly"
    (base / "paginas").mkdir(parents=True, exist_ok=True)
    (base / "fonte").mkdir(exist_ok=True)
    bundle = zipfile.ZipFile(base / "FlyXML.zip")
    pages = []
    for name in sorted(n for n in bundle.namelist() if n.endswith(".xml")):
        letter = Path(name).stem
        for k, lines in enumerate(sources.fly_pages(bundle.read(name).decode("utf-8")), 1):
            if lines:
                pages.append((letter, k, lines))
    order = random.Random("exp-046-fly").sample(pages, len(pages))
    license_note = TERMS["fly"][1]
    with open(base / "manifesto.jsonl", "a", encoding="utf-8") as manifest:
        terms_url = TERMS["fly"][0]
        data = fetch_urllib(terms_url)
        (base / "termos.html").write_bytes(data)
        record(manifest, terms_url, base / "termos.html", data, license_note, "termos")
        record(
            manifest,
            f"{FLY}/download.php?file=FlyXML.zip",
            base / "FlyXML.zip",
            (base / "FlyXML.zip").read_bytes(),
            license_note,
            "transcricao",
        )
        taken, skipped = 0, 0
        for letter, k, lines in order:
            if taken >= PAGES:
                break
            info = fetch_urllib(f"{FLY}/index.php?page=infoLetter&carta={letter}.xml").decode(
                "utf-8", "replace"
            )
            total = len(set(re.findall(rf"viewImg\.php\?img={letter}_(\d+)\.jpg", info)))
            letter_pages = len(sources.fly_pages(bundle.read(f"{letter}.xml").decode("utf-8")))
            if total != letter_pages:  # imagens e páginas da transcrição não batem
                skipped += 1
                continue
            page = f"{letter}_{k}"
            url = f"{FLY}/cartas/{page}.jpg"
            data = fetch_urllib(url)
            target = base / "paginas" / f"{page}.jpg"
            target.write_bytes(data)
            record(manifest, url, target, data, license_note, "imagem")
            save_lines(base / "fonte", page, lines)
            taken += 1
            time.sleep(1)
    print(json.dumps({"fonte": "fly", "paginas": taken, "puladas_por_contagem": skipped}))
    return 0


def sample_ldod() -> int:
    base = ROOT / "ldod"
    (base / "paginas").mkdir(parents=True, exist_ok=True)
    (base / "fonte").mkdir(exist_ok=True)
    (base / "html").mkdir(exist_ok=True)
    selection = json.loads((base / "selecao.json").read_text(encoding="utf-8"))
    license_note = TERMS["ldod"][1]
    taken = 0
    with open(base / "manifesto.jsonl", "a", encoding="utf-8") as manifest:
        terms_url = TERMS["ldod"][0]
        data = fetch_powershell(terms_url, base / "termos.html")
        record(manifest, terms_url, base / "termos.html", data, license_note, "termos")
        for doc in selection["docs"]:
            name = doc["wit"].rsplit("/", 1)[-1]
            url = (
                f"{LDOD}/fragments/fragment/inter/authorial?interp%5B%5D={doc['interp']}"
                "&diff=false&del=true&ins=true&subst=true&notes=false&facs=false"
            )
            target = base / "html" / f"{name}.html"
            data = fetch_powershell(url, target)
            record(manifest, url, target, data, license_note, "transcricao")
            pages = sources.ldod_pages(data.decode("utf-8", "replace"))
            if len(pages) != len(doc["facs"]):
                print(f"{name}: {len(pages)} páginas com texto contra {len(doc['facs'])} imagens")
                continue
            for k, (facs, lines) in enumerate(zip(doc["facs"], pages, strict=True), 1):
                page = f"{name}_{k}"
                image = base / "paginas" / f"{page}.jpg"
                data = fetch_powershell(LDOD + facs, image)
                record(manifest, LDOD + facs, image, data, license_note, "imagem")
                save_lines(base / "fonte", page, lines)
                taken += 1
                time.sleep(1)
    print(json.dumps({"fonte": "ldod", "paginas": taken}))
    return 0


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    which = (argv or sys.argv[1:] or [""])[0]
    return {"fly": sample_fly, "ldod": sample_ldod}[which]()


if __name__ == "__main__":
    raise SystemExit(main())
