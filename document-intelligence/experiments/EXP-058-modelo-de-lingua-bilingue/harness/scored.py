"""EXP-058 — a busca em feixe do EXP-057, devolvendo também a pontuação da leitura, e a escolha da
língua por linha. Python puro.

Pontuação: ``log P_ctc + α · log P_lm + β · tamanho``, a mesma com que o EXP-057 ordena o feixe.
"""

from __future__ import annotations

import math

NEG = -math.inf


def _lae(a: float, b: float) -> float:
    if a == NEG:
        return b
    if b == NEG:
        return a
    if a > b:
        return a + math.log1p(math.exp(b - a))
    return b + math.log1p(math.exp(a - b))


def _log(p: float) -> float:
    return math.log(p) if p > 0 else NEG


def prefix_beam_scored(frames, lm, alpha: float, beta: float, width: int) -> tuple[str, float]:
    """O ``prefix_beam`` do EXP-057, linha por linha, devolvendo ``(leitura, pontuação)``."""
    beams = {"": (0.0, NEG)}  # prefixo → (log p terminando em branco, log p terminando em letra)
    bonus = {"": 0.0}  # prefixo → α · log P_lm + β · tamanho

    def extend(prefix: str, char: str) -> str:
        new = prefix + char
        if new not in bonus:
            gain = beta
            if lm is not None and alpha:
                gain += alpha * lm.logprob(lm.context(prefix), char)
            bonus[new] = bonus[prefix] + gain
        return new

    for blank, chars in frames:
        log_blank = _log(blank)
        nxt: dict[str, list[float]] = {}

        for prefix, (pb, pnb) in beams.items():
            total = _lae(pb, pnb)
            entry = nxt.setdefault(prefix, [NEG, NEG])
            entry[0] = _lae(entry[0], total + log_blank)
            last = prefix[-1] if prefix else None
            for char, p in chars:
                lp = _log(p)
                new = extend(prefix, char)
                target = nxt.setdefault(new, [NEG, NEG])
                if char == last:
                    target[1] = _lae(target[1], pb + lp)
                    entry[1] = _lae(entry[1], pnb + lp)
                else:
                    target[1] = _lae(target[1], total + lp)
        ranked = sorted(nxt.items(), key=lambda kv: _lae(*kv[1]) + bonus[kv[0]], reverse=True)
        beams = {prefix: tuple(scores) for prefix, scores in ranked[:width]}
    text, scores = max(beams.items(), key=lambda kv: _lae(*kv[1]) + bonus[kv[0]])
    return text, _lae(*scores) + bonus[text]


def select(frames, lms: dict, alpha: float, beta: float, width: int):
    """Decodifica com cada modelo e fica com a leitura de maior pontuação (empate: o primeiro).

    Devolve ``(leitura, nome do modelo, pontuações por modelo)``.
    """
    best_text, best_name, scores = None, None, {}
    for name, model in lms.items():
        text, score = prefix_beam_scored(frames, model, alpha, beta, width)
        scores[name] = score
        if best_name is None or score > scores[best_name]:
            best_text, best_name = text, name
    return best_text, best_name, scores
