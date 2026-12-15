"""EXP-065 — modelos de língua do português com o texto do BRESSAY treino.

* K1 = as linhas do PTPD (as mesmas do EXP-059) + as linhas do BRESSAY treino do catálogo;
* K2 = PTPD + BRESSAY treino repetido 3 vezes;
* saem as linhas do BRESSAY que contêm uma linha de medida inteira (val 500, desenvolvimento,
  teste), pela regra do EXP-057; podas k = 2 e 3, como no EXP-059.

Grava os modelos e as contagens só no D: (os modelos guardam n-gramas do texto). Ambiente do
subprojeto.

Uso:
* ``python construir.py``: K1, K2 e as podas;
* ``python construir.py memoria``: memória a mais para carregar o português e o ENPD, por condição e
  poda, cada medida num processo novo;
* ``python construir.py parafrase``: quantas linhas do teste do BRESSAY têm uma linha do texto de
  treino a distância ≤ 10 %.
"""

from __future__ import annotations

import json
import pickle
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from comum import CONDITIONS, DI, SEEDS, WORK, WORK064, r059, read_json, write_json

KS = (1, 2, 3)
REPEAT = {"K1": 1, "K2": 3}
MEASURE_SETS = ("validacao", "bressay", "gnhk", "autor", "ldod")
PARAPHRASE = 0.10


def lm_path(cond: str, k: int = 1) -> Path:
    if cond == "D":
        return r059().lm_path("PTPD", k)
    if cond == "EN":
        return r059().lm_path("ENPD", k)
    suffix = "" if k == 1 else f"-k{k}"
    return WORK / "modelos" / f"{cond}{suffix}.lm.pkl"


def filter_lines(lines: list[str], needle_list: list[str], contaminated) -> tuple[list[str], int]:
    """Tira as linhas que contêm uma linha de medida; devolve as que ficam e quantas saíram."""
    kept = [line for line in lines if not contaminated(" ".join(line.split()), needle_list)]
    return kept, len(lines) - len(kept)


def mix(ptpd: list[str], bressay: list[str], repeat: int) -> list[str]:
    return [*ptpd, *(bressay * repeat)]


def measure_refs() -> list[str]:
    refs = [r["ref"] for r in read_json(WORK / "probs-B1" / "dev.json")]
    for name in MEASURE_SETS:
        refs.extend(r["ref"] for r in read_json(WORK064 / f"probs-{SEEDS[0]}" / f"{name}.json"))
    return refs


def bressay_train_text() -> list[str]:
    sys.path.insert(0, str(DI))
    from tools.catalogo.catalog import Catalog

    cat = Catalog()
    try:
        rows = cat.db.execute(
            "SELECT text FROM items WHERE source_id = 'upe-bressay' AND split = 'train'"
            " AND status = 'APPROVED' ORDER BY item_id"
        ).fetchall()
    finally:
        cat.close()
    return [row[0] for row in rows if row[0]]


def build() -> None:
    run = r059()
    corpus = run.r057.corpus
    characters = run._characters()
    ptpd, ptpd_info = run._texts("PTPD", run._needles())
    raw = bressay_train_text()
    bressay, removed = filter_lines(
        [run.r057.norm(t) for t in raw], corpus.needles(measure_refs()), corpus.contaminated
    )
    info = {
        "ptpd": {"linhas": len(ptpd), "caracteres": ptpd_info["caracteres"]},
        "bressay": {
            "linhas": len(raw),
            "tiradas_por_contaminacao": removed,
            "linhas_usadas": len(bressay),
            "caracteres": sum(len(t) for t in bressay),
        },
    }
    (WORK / "modelos").mkdir(parents=True, exist_ok=True)
    for cond, repeat in REPEAT.items():
        model = run.r057.lm_mod.CharLM(run.ORDER, characters[1:])
        model.fit(mix(ptpd, bressay, repeat))
        info[cond] = {"pico_gb": run.r057.peak_gb(), "ngramas": {"1": len(model.counts)}}
        if info[cond]["pico_gb"] > run.MAX_LM_GB:
            raise SystemExit(f"{cond}: pico de {info[cond]['pico_gb']} GB")
        with lm_path(cond).open("wb") as handle:
            pickle.dump(model, handle, protocol=pickle.HIGHEST_PROTOCOL)
        for k in KS[1:]:
            pruned = run.tools.prune(model, k)
            info[cond]["ngramas"][str(k)] = len(pruned.counts)
            with lm_path(cond, k).open("wb") as handle:
                pickle.dump(pruned, handle, protocol=pickle.HIGHEST_PROTOCOL)
            del pruned
        del model
        write_json(WORK / "modelos.json", info)
        print(cond, json.dumps(info[cond]), flush=True)


def memory_child(cond: str, k: int) -> None:
    run = r059()
    before = run.working_set_mb()
    models = [_load(lm_path(cond, k)), _load(lm_path("EN", k))]
    after = run.working_set_mb()
    disk = (lm_path(cond, k).stat().st_size + lm_path("EN", k).stat().st_size) / 1e6
    print(json.dumps({"mb_a_mais": round(after - before, 1), "disco_mb": round(disk, 1)}))
    del models


def _load(path: Path):
    r059()
    with path.open("rb") as handle:
        return pickle.load(handle)


def memory() -> None:
    out = {}
    for cond in CONDITIONS:
        for k in KS:
            result = subprocess.run(
                [sys.executable, __file__, "_memoria", cond, str(k)],
                capture_output=True,
                text=True,
                check=True,
            )
            out[f"{cond} k={k}"] = json.loads(result.stdout.strip().splitlines()[-1])
            print(cond, k, json.dumps(out[f"{cond} k={k}"]), flush=True)
    write_json(WORK / "memoria.json", out)


def word_trigrams(text: str) -> set[tuple[str, ...]]:
    words = text.split()
    return {tuple(words[i : i + 3]) for i in range(len(words) - 2)}


def near_copies(tests: list[str], train: list[str], distance, limit: float = PARAPHRASE) -> int:
    """Quantas linhas de ``tests`` têm uma linha de ``train`` a distância ≤ ``limit`` (pelo
    tamanho da linha de teste). Só compara linhas que dividem um trigrama de palavras."""
    index: dict[tuple[str, ...], list[int]] = defaultdict(list)
    for n, line in enumerate(train):
        for gram in word_trigrams(line):
            index[gram].append(n)
    found = 0
    for text in tests:
        candidates = {n for gram in word_trigrams(text) for n in index.get(gram, ())}
        for n in candidates:
            other = train[n]
            if abs(len(other) - len(text)) > limit * len(text):
                continue
            if distance(text, other) <= limit * len(text):
                found += 1
                break
    return found


def paraphrase() -> None:
    run = r059()
    _, _, dec = run.r057._support()
    train = [run.r057.norm(t) for t in bressay_train_text()]
    tests = [r["ref"] for r in read_json(WORK064 / f"probs-{SEEDS[0]}" / "bressay.json")]
    info = read_json(WORK / "modelos.json")
    info["parafrase"] = {"teste": len(tests), "perto_de_uma_linha_de_treino": near_copies(
        tests, train, dec.distance
    )}
    write_json(WORK / "modelos.json", info)
    print(json.dumps(info["parafrase"]))


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    if not args:
        build()
    elif args[0] == "memoria":
        memory()
    elif args[0] == "_memoria":
        memory_child(args[1], int(args[2]))
    elif args[0] == "parafrase":
        paraphrase()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
