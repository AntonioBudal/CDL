"""EXP-064 — ingere no catálogo (fonte ``upe-bressay``) só as linhas das páginas da divisão oficial
de TREINO do BRESSAY, com a pessoa (a página) e a divisão em cada item. Antes de gravar, confere os
congelados: nenhum id, página ou SHA-256 da BRESSAY validação congelada
(``splits/validacao-v1.json``) nem do BRESSAY teste 2.000 (medida do EXP-031P). Um choque para
tudo, antes de gravar qualquer item.

Ambiente do subprojeto, PYTHONPATH no ``document-intelligence/``. Só números na saída.

Uso: ``python ingerir_bressay.py``
"""

from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ZIP = Path("C:/Users/User/caderno/document-intelligence/dataset/raw/exp-001/bressay.zip")
FROZEN_VAL = ROOT / "splits" / "validacao-v1.json"
FROZEN_TEST = Path("D:/Leitorum-DI/trabalho/exp-031p/medida/bressay.json")
WORK = Path("D:/Leitorum-DI/trabalho/exp-064")
SOURCE = "upe-bressay"
PREFIX = "bressay/data/lines/"


class FrozenClashError(RuntimeError):
    pass


def page_of(line_id: str) -> str:
    """``6439-029-04-02`` → ``6439-029`` (a página, que no BRESSAY é uma pessoa)."""
    return "-".join(line_id.split("-")[:2])


def training_lines(names: list[str], training_pages: set[str]) -> list[str]:
    """Caminhos dos PNG de linha cujas páginas estão na divisão de treino."""
    out = []
    for name in sorted(names):
        if not (name.startswith(PREFIX) and name.endswith(".png")):
            continue
        if name[len(PREFIX) :].split("/")[0] in training_pages:
            out.append(name)
    return out


def frozen_guard(lines: list[tuple[str, str]], frozen: dict) -> None:
    """``lines`` = (id, sha256 do PNG); ``frozen`` = {"ids", "paginas", "sha256"}. Para no primeiro
    choque, antes de gravar."""
    for line_id, digest in lines:
        if line_id in frozen["ids"]:
            raise FrozenClashError(f"id congelado no treino: {line_id}")
        if page_of(line_id) in frozen["paginas"]:
            raise FrozenClashError(f"página congelada no treino: {page_of(line_id)}")
        if digest in frozen["sha256"]:
            raise FrozenClashError(f"imagem congelada no treino: {line_id}")


def load_frozen() -> dict:
    val = json.loads(FROZEN_VAL.read_text("utf-8"))["conjuntos"]["bressay_val"]
    test = json.loads(FROZEN_TEST.read_text("utf-8"))
    ids = {e["id"] for e in val} | {e["id"] for e in test}
    digests = {e["sha256"] for e in val}
    digests |= {hashlib.sha256(Path(e["image"]).read_bytes()).hexdigest() for e in test}
    return {"ids": ids, "paginas": {page_of(i) for i in ids}, "sha256": digests}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    from tools.catalogo import Catalog  # aqui: os testes importam o módulo sem o catálogo

    archive = zipfile.ZipFile(ZIP)
    sets = {
        s: {p.decode() for p in archive.read(f"bressay/sets/{s}.txt").split()}
        for s in ("training", "validation", "test")
    }
    if sets["training"] & (sets["validation"] | sets["test"]):
        raise FrozenClashError("divisão oficial com página repetida")
    names = training_lines(archive.namelist(), sets["training"])
    frozen = load_frozen()
    frozen["paginas"] |= sets["validation"] | sets["test"]
    lines = [(Path(n).stem, hashlib.sha256(archive.read(n)).hexdigest()) for n in names]
    frozen_guard(lines, frozen)
    report = {
        "paginas_treino": len(sets["training"]),
        "linhas": len(names),
        "congelados": {
            "ids": len(frozen["ids"]),
            "paginas": len(frozen["paginas"]),
            "sha256": len(frozen["sha256"]),
        },
    }
    cat = Catalog()
    counts: dict[str, int] = {}
    try:
        for name in names:
            line_id = Path(name).stem
            text = archive.read(name[:-4] + ".txt").decode("utf-8").strip()
            result = cat.ingest_line(
                SOURCE,
                line_id,
                image=archive.read(name),
                text=text,
                language="pt",
                era="contemporâneo",
                script="manuscrito",
                writer=page_of(line_id),
                split="train",
                transcription_type="linha",
                acquired_via="bressay.zip (EXP-001), divisão training.txt",
            )
            key = result.reason or ("ok" if result.stored else "sem_arquivo")
            counts[key] = counts.get(key, 0) + 1
        cat.flush()
    finally:
        cat.close()
    report["ingestao"] = counts
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "ingestao.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
