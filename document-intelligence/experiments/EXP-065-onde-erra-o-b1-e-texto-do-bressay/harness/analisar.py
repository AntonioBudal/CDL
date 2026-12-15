"""EXP-065 — onde o B1 erra, no desenvolvimento do BRESSAY (só números).

Para cada semente, sobre o guloso e sobre D*:
* repartição do erro em omissão, troca e inserção;
* tetos por classe: erros que sobram se maiúscula, acentos, pontuação ou espaços forem
  ignorados, sobre o número de caracteres da referência; a diferença para o CER é o máximo que
  resolver a classe renderia;
* linhas perdidas (CER ≥ 50 %), faixas de tamanho, pessoas (páginas) e caracteres fora do alfabeto.

Uso: ``python analisar.py``
"""

from __future__ import annotations

import json
import statistics
import sys
import unicodedata

from comum import SEEDS, WORK, page_of, r059, read_json, write_json

LOST = 0.5
LENGTH_BINS = ((0, 20), (20, 40), (40, 60), (60, 10_000))


def ops(ref: str, hyp: str) -> dict[str, int]:
    """Omissões, trocas e inserções de um alinhamento de distância mínima."""
    n, m = len(ref), len(hyp)
    d = [list(range(m + 1))] + [[i] + [0] * m for i in range(1, n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(
                d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1])
            )
    out = {"omissoes": 0, "trocas": 0, "insercoes": 0}
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i][j] == d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            out["trocas"] += ref[i - 1] != hyp[j - 1]
            i, j = i - 1, j - 1
        elif i > 0 and d[i][j] == d[i - 1][j] + 1:
            out["omissoes"] += 1
            i -= 1
        else:
            out["insercoes"] += 1
            j -= 1
    return out


def no_case(text: str) -> str:
    return text.lower()


def no_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    kept = "".join(c for c in decomposed if not unicodedata.combining(c))
    return unicodedata.normalize("NFC", kept)


def no_punctuation(text: str) -> str:
    return " ".join("".join(c for c in text if not unicodedata.category(c).startswith("P")).split())


def no_spaces(text: str) -> str:
    return text.replace(" ", "")


CLASSES = {
    "maiusculas": no_case,
    "acentos": no_accents,
    "pontuacao": no_punctuation,
    "espacos": no_spaces,
}


def ceilings(pairs: list[tuple[str, str]], distance) -> dict:
    """CER real e, por classe, o CER com a classe ignorada (sobre os caracteres originais)."""
    chars = sum(len(r) for r, _ in pairs) or 1
    base = sum(distance(r, h) for r, h in pairs)
    out = {"cer": round(base / chars, 4)}
    for name, fn in CLASSES.items():
        left = sum(distance(fn(r), fn(h)) for r, h in pairs)
        out[f"sem_{name}"] = round(left / chars, 4)
    return out


def breakdown(pairs: list[tuple[str, str, str]], distance, alphabet: set[str]) -> dict:
    """``pairs`` = (id, ref, hyp)."""
    chars = sum(len(r) for _, r, _ in pairs) or 1
    errors = [distance(r, h) for _, r, h in pairs]
    total = sum(errors) or 1
    counted = {"omissoes": 0, "trocas": 0, "insercoes": 0}
    for _, r, h in pairs:
        for name, value in ops(r, h).items():
            counted[name] += value
    lost = [e for (_, r, _), e in zip(pairs, errors, strict=True) if e >= LOST * max(1, len(r))]
    bins = {}
    for low, high in LENGTH_BINS:
        sel = [(r, e) for (_, r, _), e in zip(pairs, errors, strict=True) if low <= len(r) < high]
        n = sum(len(r) for r, _ in sel)
        bins[f"{low}-{high if high < 10_000 else ''}"] = {
            "linhas": len(sel),
            "cer": round(sum(e for _, e in sel) / n, 4) if n else None,
        }
    pages: dict[str, list[int]] = {}
    for (line_id, r, _), e in zip(pairs, errors, strict=True):
        acc = pages.setdefault(page_of(line_id), [0, 0])
        acc[0] += e
        acc[1] += len(r)
    page_cer = sorted((e / max(1, n), e) for e, n in pages.values())
    worst = page_cer[-max(1, len(page_cer) // 10) :]
    outside = [c for _, r, _ in pairs for c in r if c not in alphabet]
    outside_lines = [
        e for (_, r, _), e in zip(pairs, errors, strict=True) if any(c not in alphabet for c in r)
    ]
    return {
        "linhas": len(pairs),
        "caracteres": chars,
        **ceilings([(r, h) for _, r, h in pairs], distance),
        "operacoes": {k: round(v / total, 4) for k, v in counted.items()},
        "linhas_perdidas": {
            "linhas": len(lost),
            "fracao_das_linhas": round(len(lost) / max(1, len(pairs)), 4),
            "fracao_do_erro": round(sum(lost) / total, 4),
        },
        "por_tamanho": bins,
        "pessoas": {
            "paginas": len(page_cer),
            "cer_mediana": round(statistics.median(c for c, _ in page_cer), 4),
            "cer_pior": round(page_cer[-1][0], 4),
            "fracao_do_erro_10pc_piores": round(sum(e for _, e in worst) / total, 4),
        },
        "fora_do_alfabeto": {
            "caracteres": len(outside),
            "linhas": len(outside_lines),
            "fracao_do_erro_dessas_linhas": round(sum(outside_lines) / total, 4),
        },
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    run = r059()
    _, _, dec = run.r057._support()
    alphabet = set(run._characters()[1:])
    reads = read_json(WORK / "leituras.json")
    out = {}
    for seed in SEEDS:
        for label in ("g", "D*"):
            rows = reads[f"{seed}/{label}"]["dev"]
            pairs = [(r["id"], r["ref"], r["hyp"]) for r in rows]
            out[f"{seed}/{label}"] = breakdown(pairs, dec.distance, alphabet)
            print(seed, label, json.dumps(out[f"{seed}/{label}"]["cer"]), flush=True)
    write_json(WORK / "analise.json", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
