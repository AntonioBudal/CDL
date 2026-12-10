"""EXP-059 — validação em inglês: linhas do GNHK **treino** que não estão na lista G1 (o treino do
R1), 500 linhas sorteadas com a semente ``exp-059``, lidas do catálogo. (O plano pedia fotos fora da
G1, mas as 2.000 linhas da G1 cobrem todas as fotos; ver o relatório. As linhas são limpas para o
leitor do site, que nunca viu o GNHK, mas dividem fotos com o treino do R1.) Grava
``D:/Leitorum-DI/trabalho/exp-059/validacao-gnhk.json`` (id, imagem, texto; fora do Git) e
``validacao-gnhk-fotos.json`` (só os ids das fotos e o número de linhas). Ambiente do subprojeto.

Uso: ``python sets.py``
"""

from __future__ import annotations

import json
import random
import sqlite3
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-059")
CATALOG = Path("D:/Leitorum-DI/catalogo/catalogo.sqlite")
OBJECTS = Path("D:/Leitorum-DI/objetos")
G1 = Path("D:/Leitorum-DI/trabalho/exp-045/listas/G1.json")
SIZE, SEED = 500, "exp-059"


def photo_of(native_id: str) -> str:
    """``eng_AF_002-l004`` → ``eng_AF_002``."""
    return native_id.rsplit("-l", 1)[0]


def held_out_photos(rows, used_ids) -> list[dict]:
    """As linhas cujas fotos não têm nenhuma linha na lista de treino."""
    used_photos = {photo_of(i.split(":", 1)[1]) for i in used_ids if i.startswith("gnhk:")}
    return [r for r in rows if photo_of(r["native_id"]) not in used_photos]


def held_out_lines(rows, used_ids) -> list[dict]:
    """As linhas que não estão na lista de treino."""
    used = set(used_ids)
    return [r for r in rows if r["item_id"] not in used]


def sample(rows, size: int, seed: str) -> list[dict]:
    ordered = sorted(rows, key=lambda r: r["native_id"])
    picks = sorted(random.Random(seed).sample(range(len(ordered)), min(size, len(ordered))))
    return [ordered[i] for i in picks]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    con = sqlite3.connect(f"file:{CATALOG.as_posix()}?mode=ro", uri=True)
    rows = [
        {"item_id": i, "native_id": n, "text": t, "sha256": s}
        for i, n, t, s in con.execute(
            "SELECT item_id, native_id, text, sha256 FROM items "
            "WHERE source_id = 'gnhk' AND split = 'train' AND status = 'APPROVED' "
            "AND sha256 IS NOT NULL"
        )
    ]
    used = [item["id"] for item in json.loads(G1.read_text("utf-8"))]
    photo_pool = held_out_photos(rows, used)
    pool = held_out_lines(rows, used)
    chosen = sample(pool, SIZE, SEED)
    out = [
        {
            "id": r["item_id"],
            "image": str(OBJECTS / r["sha256"][:2] / r["sha256"]),
            "text": r["text"],
        }
        for r in chosen
    ]
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "validacao-gnhk.json").write_text(json.dumps(out, ensure_ascii=False), "utf-8")
    photos = sorted({photo_of(r["native_id"]) for r in pool})
    info = {
        "linhas_gnhk_treino": len(rows),
        "fotos_sem_linha_na_g1": len({photo_of(r["native_id"]) for r in photo_pool}),
        "fotos_com_linhas_fora_da_g1": len(photos),
        "linhas_fora_da_g1": len(pool),
        "sorteadas": len(out),
        "semente": SEED,
        "fotos": photos,
    }
    (WORK / "validacao-gnhk-fotos.json").write_text(json.dumps(info, indent=1), "utf-8")
    print(json.dumps({k: v for k, v in info.items() if k != "fotos"}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
