"""EXP-059 — poda do modelo de língua do EXP-057 e escolha da poda. Python puro.

``prune(model, k)`` tira os n-gramas de ordem ≥ 2 com contagem menor que ``k`` e reconta os totais
de Witten-Bell (``stats``) sobre o que fica; assim cada nível continua somando 1 e o modelo podado
segue sendo uma distribuição sobre o alfabeto.
"""

from __future__ import annotations

TOLERANCE = 0.003  # perda máxima de CER médio para aceitar uma poda


def prune(model, k: int):
    """Cópia podada de um ``CharLM`` (``k`` ≤ 1 devolve uma cópia sem poda)."""
    pruned = model.__class__(model.order, model.alphabet)
    counts = {key: c for key, c in model.counts.items() if len(key) == 1 or c >= k}
    stats: dict[str, list[int]] = {}
    for key, c in counts.items():
        stat = stats.setdefault(key[:-1], [0, 0])
        stat[0] += c
        stat[1] += 1
    pruned.counts = counts
    pruned.stats = stats
    return pruned


def choose_k(cer_by_k: dict[int, float], tolerance: float = TOLERANCE) -> int:
    """O maior ``k`` cuja perda contra o sem poda (``k`` = 1) fica dentro da tolerância."""
    base = cer_by_k[1]
    ok = [k for k, cer in cer_by_k.items() if round(cer - base, 4) <= tolerance]
    return max(ok)
