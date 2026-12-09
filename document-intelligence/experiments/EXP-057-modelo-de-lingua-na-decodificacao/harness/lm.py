"""EXP-057 — modelo de língua de caracteres: contagens de n-gramas e interpolação de Witten-Bell,
descendo até a distribuição uniforme sobre o alfabeto do leitor. Python puro.

Letras fora do alfabeto partem o texto: nenhum n-grama passa por elas.
"""

from __future__ import annotations

import math

BOS = "\x02"


class CharLM:
    def __init__(self, order: int, alphabet) -> None:
        self.order = order
        self.alphabet = sorted(set(alphabet))
        self._known = set(self.alphabet)
        self._floor = 1 / len(self.alphabet)
        self.counts: dict[str, int] = {}  # contexto + letra → contagem
        self.stats: dict[str, list[int]] = {}  # contexto → [total, tipos]
        self._cache: dict[tuple[str, str], float] = {}

    def _segments(self, text: str):
        current = []
        for char in text:
            if char in self._known:
                current.append(char)
            elif current:
                yield "".join(current)
                current = []
        if current:
            yield "".join(current)

    def fit(self, texts) -> None:
        pad = BOS * (self.order - 1)
        for text in texts:
            for segment in self._segments(text):
                padded = pad + segment
                for i in range(len(pad), len(padded)):
                    char = padded[i]
                    for k in range(self.order):
                        key = padded[i - k : i] + char
                        seen = self.counts.get(key)
                        if seen is None:
                            self.counts[key] = 1
                            stat = self.stats.setdefault(padded[i - k : i], [0, 0])
                            stat[0] += 1
                            stat[1] += 1
                        else:
                            self.counts[key] = seen + 1
                            self.stats[padded[i - k : i]][0] += 1
        self._cache.clear()

    def context(self, prefix: str) -> str:
        """Os últimos ``order - 1`` caracteres do prefixo, com o início de texto marcado."""
        if self.order == 1:
            return ""
        return (BOS * (self.order - 1) + prefix)[-(self.order - 1) :]

    def logprob(self, context: str, char: str) -> float:
        context = context[-(self.order - 1) :] if self.order > 1 else ""
        key = (context, char)
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        prob = self._floor
        for k in range(len(context) + 1):
            ctx = context[len(context) - k :]
            stat = self.stats.get(ctx)
            if stat is None:
                continue
            total, types = stat
            prob = (self.counts.get(ctx + char, 0) + types * prob) / (total + types)
        value = math.log(prob)
        self._cache[key] = value
        return value
