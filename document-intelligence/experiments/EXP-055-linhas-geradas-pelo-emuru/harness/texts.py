"""EXP-055 — frases do corpus em domínio público do EXP-031P (Dom Casmurro, Wikisource) para o
Emuru e para as fontes. Ambiente do subprojeto (só stdlib).

Uso: ``python texts.py --n 6000`` (grava ``frases.json`` com N + 40 frases; as 40 primeiras são do
piloto). Os estilos (``styles.py``) precisam existir antes.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-055")
WORK031 = Path("D:/Leitorum-DI/trabalho/exp-031p")
SEED = "exp-055"
PILOT = 40


def sentences(corpus: str, count: int, seed: str, charset: set[str]) -> list[str]:
    """``count`` trechos de 3 a 10 palavras seguidas, só com caracteres do ``charset`` (o espaço
    sempre vale); um trecho com caractere fora dele é trocado por outro sorteio."""
    rng = random.Random(seed)
    words = corpus.split()
    out: list[str] = []
    while len(out) < count:
        start = rng.randrange(0, max(1, len(words) - 12))
        text = " ".join(words[start : start + rng.randint(3, 10)])
        if all(c == " " or c in charset for c in text):
            out.append(text)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=6000)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    corpus = json.loads((WORK031 / "corpus-dominio-publico.json").read_text("utf-8"))["text"]
    charset = set(json.loads((WORK031 / "charset.json").read_text("utf-8"))["characters"])
    style_ids = [s["id"] for s in json.loads((WORK / "estilos.json").read_text("utf-8"))]
    rng = random.Random(f"{SEED}-estilo")
    items = []
    for index, text in enumerate(sentences(corpus, args.n + PILOT, SEED, charset)):
        sid = f"{index:05d}"
        items.append(
            {
                "id": sid,
                "text": text,
                "style": rng.choice(style_ids),
                "seed": f"{SEED}-{sid}",
                "pilot": index < PILOT,
            }
        )
    (WORK / "frases.json").write_text(json.dumps(items, ensure_ascii=False, indent=0), "utf-8")
    accented = sum(any(c in "áàâãéêíóôõúç" for c in i["text"].lower()) for i in items)
    print(json.dumps({"frases": len(items), "com_acento": accented}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
