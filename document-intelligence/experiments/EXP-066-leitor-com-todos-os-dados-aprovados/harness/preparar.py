"""EXP-066 — monta a lista do B2 pelo catálogo (BFL inteira, BRESSAY treino inteiro e GNHK nos
12,5 % do B1), confere os congelados e abre um ciclo ``produto`` por semente.

Os SHA-256 do catálogo são do PNG padronizado (64 px, cinza); os dos conjuntos de medida, do arquivo
original. No BRESSAY e no GNHK teste, quem protege é o id e a página ou foto.

Ambiente do subprojeto, PYTHONPATH no ``document-intelligence/``. Só números na saída.

Uso: ``python preparar.py``
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

from base import (
    BATCH,
    DI,
    EXPERIMENTS,
    MAX_PASSES,
    PASS_STEPS,
    SEEDS,
    TRABALHO,
    WORK,
    load,
    read_json,
    write_json,
)

p064 = load(EXPERIMENTS / "EXP-064-leitor-do-produto-com-bfl-e-bressay/harness/preparar.py", "p064")
SIZES = {"ufpr-bfl": 11923, "upe-bressay": 19565, "gnhk": 4498}
GNHK_SHARE = 0.125
RECIPE = "exp-066 {cond}: até {steps} passos x 16 ({passes} passadas), lr 2.5e-5, margem 640"


class FrozenClashError(RuntimeError):
    pass


def choose_gnhk(rows, g1_ids: list[str], val_ids: set[str], size: int) -> list[str]:
    """``rows`` = (item_id, foto). As linhas do G1 mais um sorteio com cota igual por foto."""
    if set(g1_ids) & val_ids:
        raise ValueError("a lista do G1 tem linha da GNHK val")
    taken = set(g1_ids) | val_ids
    free = [(i, photo) for i, photo in rows if i not in taken]
    return sorted([*g1_ids, *p064.pick.by_key(free, size - len(g1_ids), "exp-066-gnhk")])


def check_size(counts: dict[str, int]) -> None:
    if counts != SIZES:
        raise ValueError(f"lista fora da spec: {counts}")
    total = sum(counts.values())
    if abs(counts["gnhk"] / total - GNHK_SHARE) > 0.001:
        raise ValueError("o GNHK saiu dos 12,5 %")
    if math.ceil(total / BATCH) != PASS_STEPS:
        raise ValueError("uma passada não dá os passos da spec")


def frozen_guard(items: list[dict], frozen: dict) -> None:
    for item in items:
        if item["item_id"] in frozen["ids"] or item["native_id"] in frozen["ids"]:
            raise FrozenClashError(f"id congelado no treino: {item['item_id']}")
        if item["writer"] in frozen["grupos"]:
            raise FrozenClashError(f"grupo congelado no treino: {item['writer']}")
        if item["sha256"] in frozen["sha256"]:
            raise FrozenClashError(f"sha256 congelado no treino: {item['item_id']}")


def load_frozen() -> dict:
    measure = TRABALHO / "exp-031p" / "medida"
    bressay = read_json(measure / "bressay.json")
    gnhk = read_json(measure / "gnhk.json")
    dev = read_json(TRABALHO / "exp-065" / "dev.json")
    others = [
        *read_json(TRABALHO / "exp-059" / "validacao-gnhk.json"),
        *read_json(TRABALHO / "exp-063" / "conjuntos.json")["ldod"],
        *read_json(TRABALHO / "exp-052" / "A2" / "autor.json"),
    ]
    val = read_json(DI / "splits" / "validacao-v1.json")["conjuntos"]
    val_entries = [*val["bressay_val"], *val["gnhk_val"]]
    ids = {e["id"] for e in [*bressay, *gnhk, *dev, *others, *val_entries]}
    # no BRESSAY, a página é a pessoa
    pages = {e["id"].rsplit("-", 2)[0] for e in [*bressay, *dev, *val["bressay_val"]]}
    photos = {e["id"].rsplit("-l", 1)[0] for e in gnhk}
    digests = {e["sha256"] for e in val_entries}
    for entry in [*bressay, *gnhk, *dev, *others]:
        digests.add(hashlib.sha256(Path(entry["image"]).read_bytes()).hexdigest())
    return {"ids": ids, "grupos": pages | photos, "sha256": digests}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    from tools.catalogo import Catalog  # aqui: os testes importam o módulo sem o catálogo

    if (WORK / "preparo.json").is_file():
        raise SystemExit("já preparado: os ciclos estão abertos")
    charset = p064.pick.groups.load_charset(p064.WORK031 / "charset.json")
    g1 = {e["id"] for e in read_json(p064.WORK045 / "listas" / "G1.json")}
    val_gnhk = {e["id"] for e in read_json(TRABALHO / "exp-059" / "validacao-gnhk.json")}
    cat = Catalog()
    try:
        pool: dict[str, list[dict]] = {}
        for source in SIZES:
            rows = cat.db.execute(
                "SELECT item_id, native_id, writer, sha256, text FROM items WHERE source_id = ?"
                " AND split = 'train' AND status = 'APPROVED' AND sha256 IS NOT NULL"
                " ORDER BY item_id",
                (source,),
            )
            pool[source] = [
                dict(r) for r in rows if p064.pick.groups.valid_text(r["text"], charset)
            ]
        photos = [(r["item_id"], r["writer"]) for r in pool["gnhk"]]
        g1_gnhk = [i for i, _ in photos if i in g1]
        picked = set(choose_gnhk(photos, g1_gnhk, val_gnhk, SIZES["gnhk"]))
        pool["gnhk"] = [r for r in pool["gnhk"] if r["item_id"] in picked]
        counts = {s: len(rows) for s, rows in pool.items()}
        check_size(counts)
        chosen = [r for rows in pool.values() for r in rows]
        frozen = load_frozen()
        frozen_guard(chosen, frozen)
        ids = [r["item_id"] for r in chosen]
        p064.only_approved({i: cat.item(i)["status"] for i in ids})
        items = p064.entries(cat, ids)
        report = {
            "linhas": counts,
            "gnhk_do_g1": len(g1_gnhk),
            "pessoas_ou_fotos": {s: len({r["writer"] for r in v}) for s, v in pool.items()},
            "congelados": {k: len(v) for k, v in frozen.items()},
            "runs": {},
        }
        for cond in SEEDS:
            write_json(WORK / "listas" / f"{cond}.json", items, indent=None)
            run_id = cat.start_run(
                "produto",
                item_ids=ids,
                recipe=RECIPE.format(cond=cond, steps=PASS_STEPS * MAX_PASSES, passes=MAX_PASSES),
                commit=p064.commit(),
                seed=int(cond.rsplit("-s", 1)[1]),
                notes=f"EXP-066 {cond}: {len(ids)} linhas; a passada final está no relatório",
            )
            ok, problems = cat.check_promotion(run_id)
            if not ok:
                raise ValueError(f"{run_id} não passa no portão: {problems[:3]}")
            report["runs"][cond] = run_id
    finally:
        cat.close()
    write_json(WORK / "preparo.json", report)
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
