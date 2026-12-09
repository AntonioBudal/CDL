"""EXP-057 — decodificação do CTC sobre colunas podadas: guloso e busca em feixe por prefixos, com
modelo de língua de caracteres opcional. Python puro.

Cada coluna é ``(p_branco, [(letra, p), ...])``, só com as letras que sobraram da poda.
Pontuação de um prefixo: ``log P_ctc + α · log P_lm + β · tamanho``.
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


def greedy(frames) -> str:
    """A letra (ou o branco) mais provável de cada coluna, sem repetições e sem brancos."""
    out, previous = [], None
    for blank, chars in frames:
        token, best = None, blank
        for char, p in chars:
            if p > best:
                token, best = char, p
        if token is not None and token != previous:
            out.append(token)
        previous = token
    return "".join(out)


def prefix_beam(frames, lm, alpha: float, beta: float, width: int) -> str:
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
    return max(beams.items(), key=lambda kv: _lae(*kv[1]) + bonus[kv[0]])[0]
