"""EXP-056 — estilos longos (uma linha do GNHK de treino por foto, entre 384 e 768 px a 64 px de
altura), frases do Dom Casmurro com o piloto estratificado por acento, 3 estilos sorteados por frase
(a 1ª e as 2 tentativas a mais) e o teto de fatias pelo tamanho da frase. Nunca a letra do autor nem
o BRESSAY. Ambiente do subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso: ``python prepare_inputs.py --n 6000`` (grava ``estilos/``, ``estilos.json`` e ``frases.json``)
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-056")
WORK031 = Path("D:/Leitorum-DI/trabalho/exp-031p")
EXP055 = Path(__file__).resolve().parents[2] / "EXP-055-linhas-geradas-pelo-emuru" / "harness"
SEED = "exp-056"
HEIGHT, MIN_WIDTH, MAX_WIDTH = 64, 384, 768
PX_PER_CHAR, SLACK, SLICE = 23.4, 1.5, 8
CAP_MIN, CAP_MAX = 16, 256
PILOT_EACH, TRIES, EXTRA_POOL = 40, 3, 600
ACCENTS = "áàâãéêíóôõúç"


def scaled_width(width: int, height: int) -> int:
    return max(1, round(width * HEIGHT / height))


def has_accent(text: str) -> bool:
    return any(c in ACCENTS for c in text.lower())


def token_cap(text: str) -> int:
    """Fatias de 8 px: 1,5 × a largura esperada (23,4 px por caractere), entre 16 e 256."""
    raw = math.ceil(round(SLACK * len(text) * PX_PER_CHAR / SLICE, 6))
    return min(CAP_MAX, max(CAP_MIN, raw))


def pick_long_styles(rows: list[dict], seed: str) -> list[dict]:
    """Uma linha por foto (``writer``), sorteada entre as que têm texto e ficam entre 384 e 768 px;
    fotos sem nenhuma ficam de fora. Saída na ordem das fotos."""
    rng = random.Random(seed)
    by_photo: dict[str, list[dict]] = {}
    for row in sorted(rows, key=lambda r: r["item_id"]):
        if not (row["text"] or "").strip():
            continue
        if not MIN_WIDTH <= scaled_width(row["width"], row["height"]) <= MAX_WIDTH:
            continue
        by_photo.setdefault(row["writer"], []).append(row)
    return [rng.choice(by_photo[photo]) for photo in sorted(by_photo)]


def pilot_split(texts: list[str], k: int) -> list[int]:
    """Índices das primeiras ``k`` frases com acento e das primeiras ``k`` sem, na ordem do
    sorteio."""
    accented = [i for i, t in enumerate(texts) if has_accent(t)][:k]
    plain = [i for i, t in enumerate(texts) if not has_accent(t)][:k]
    if len(accented) < k or len(plain) < k:
        raise ValueError("frases insuficientes para o piloto")
    return sorted(accented + plain)


def _gnhk_rows() -> list[dict]:
    from PIL import Image

    from tools.catalogo import Catalog

    cat = Catalog()
    try:
        rows = []
        query = (
            "SELECT item_id, writer, text, sha256 FROM items WHERE source_id = 'gnhk'"
            " AND status = 'APPROVED' AND split = 'train' AND sha256 IS NOT NULL"
        )
        for item_id, writer, text, sha in cat.db.execute(query).fetchall():
            path = cat.file_path(sha)
            with Image.open(path) as image:
                width, height = image.size
            rows.append(
                {
                    "item_id": item_id,
                    "writer": writer,
                    "text": text,
                    "width": width,
                    "height": height,
                    "path": str(path),
                }
            )
        return rows
    finally:
        cat.close()


def main(argv: list[str] | None = None) -> int:
    from PIL import Image

    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=6000)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    spec = importlib.util.spec_from_file_location("exp055_texts", EXP055 / "texts.py")
    texts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(texts)

    out = WORK / "estilos"
    out.mkdir(parents=True, exist_ok=True)
    rows = _gnhk_rows()
    styles = []
    for index, row in enumerate(pick_long_styles(rows, f"{SEED}-estilos")):
        sid = f"st{index:03d}"
        with Image.open(row["path"]) as image:
            image = image.convert("L").resize(
                (scaled_width(row["width"], row["height"]), HEIGHT), Image.Resampling.LANCZOS
            )
            image.save(out / f"{sid}.png")
        styles.append(
            {
                "id": sid,
                "item_id": row["item_id"],
                "text": row["text"],
                "image": str(out / f"{sid}.png"),
            }
        )
    (WORK / "estilos.json").write_text(json.dumps(styles, ensure_ascii=False, indent=0), "utf-8")

    corpus = json.loads((WORK031 / "corpus-dominio-publico.json").read_text("utf-8"))["text"]
    charset = set(json.loads((WORK031 / "charset.json").read_text("utf-8"))["characters"])
    pool = texts.sentences(corpus, args.n + EXTRA_POOL, SEED, charset)
    pilot = pilot_split(pool, PILOT_EACH)
    chosen = set(pilot)
    rest = [i for i in range(len(pool)) if i not in chosen][: args.n]
    if len(rest) < args.n:
        raise SystemExit("frases insuficientes")
    style_ids = [s["id"] for s in styles]
    rng = random.Random(f"{SEED}-estilo")
    items = []
    for index, source in enumerate(pilot + rest):
        sid = f"{index:05d}"
        text = pool[source]
        items.append(
            {
                "id": sid,
                "text": text,
                "styles": rng.sample(style_ids, TRIES),
                "cap": token_cap(text),
                "seed": f"{SEED}-{sid}",
                "pilot": index < len(pilot),
                "acento": has_accent(text),
            }
        )
    (WORK / "frases.json").write_text(json.dumps(items, ensure_ascii=False, indent=0), "utf-8")
    print(
        json.dumps(
            {
                "linhas_gnhk": len(rows),
                "fotos_com_estilo": len(styles),
                "frases": len(items),
                "piloto": len(pilot),
                "piloto_com_acento": sum(i["acento"] for i in items if i["pilot"]),
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
