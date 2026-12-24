"""Escolha da semana (FR-010): pura e repetível. Peso da língua, um terço para temas carentes, downloads e código."""
from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from statistics import median

from app.library.collector.settings import OTHERS

POOR_THEME = 5
NEIGHBOURS = 10
BURST = 20


@dataclass(frozen=True)
class Choice:
    code: str
    language: str
    downloads: int
    themes: frozenset[str] = field(default_factory=frozenset)


def burst_corrections(downloads: Mapping[int, int]) -> dict[int, int]:
    """Downloads corrigidos onde uma faixa inteira de códigos vizinhos disparou junto.

    No catálogo de 2026-11-15, os livros 78005 a 78127 tinham uns 24 mil downloads cada, contra 541 no comum: alguém
    baixou o bloco todo. Desconta a mediana dos vizinhos; um livro popular sozinho, ou entre clássicos, fica como está.
    """
    codes = sorted(downloads)
    if len(codes) <= 2 * NEIGHBOURS:
        return {}
    limit = BURST * max(1, median(downloads.values()))
    result = {}
    for i, code in enumerate(codes):
        if downloads[code] > limit:
            local = median(downloads[c] for c in codes[max(0, i - NEIGHBOURS):i + NEIGHBOURS + 1])
            if local > limit:
                result[code] = max(0, int(downloads[code] - local))
    return result


def group_of(language: str, weights: Mapping[str, int]) -> str:
    return language if language in weights else OTHERS


def split_slots(goal: int, weights: Mapping[str, int], available: Mapping[str, int]) -> dict[str, int]:
    """Divide a meta pelos pesos (maiores restos). O que uma língua não consegue preencher passa para as outras."""
    slots = {g: 0 for g in weights}
    left = goal
    while left > 0:
        open_groups = {g: w for g, w in weights.items() if w > 0 and slots[g] < available.get(g, 0)}
        if not open_groups:
            break
        total = sum(open_groups.values())
        shares = {g: left * w / total for g, w in open_groups.items()}
        given = {g: int(s) for g, s in shares.items()}
        rest = left - sum(given.values())
        for g in sorted(shares, key=lambda g: (given[g] - shares[g], g))[:rest]:
            given[g] += 1
        for g, amount in given.items():
            take = min(amount, available[g] - slots[g])
            slots[g] += take
            left -= take
    return slots


def choose(
    candidates: Iterable[Choice], *, goal: int, weights: Mapping[str, int],
    done: Mapping[str, int] | None = None, theme_counts: Mapping[str, int] | None = None,
) -> list[Choice]:
    """``done``: já feitos nesta semana por grupo de língua. ``theme_counts``: livros por tema na biblioteca."""
    done, counts = Counter(done or {}), Counter(theme_counts or {})
    groups: dict[str, list[Choice]] = defaultdict(list)
    for item in candidates:
        groups[group_of(item.language, weights)].append(item)
    for items in groups.values():
        items.sort(key=lambda c: (-c.downloads, len(c.code), c.code))
    available = {g: len(items) + done[g] for g, items in groups.items()} | {
        g: n for g, n in done.items() if g not in groups}
    slots = split_slots(goal, weights, available)
    room = max(0, goal - sum(done.values()))
    chosen: list[Choice] = []
    for group in sorted(slots, key=lambda g: (-weights[g], g)):
        amount = min(max(0, slots[group] - done[group]), room - len(chosen))
        chosen += _pick(groups.get(group, []), amount, counts)
    return chosen


def _pick(items: list[Choice], amount: int, counts: Counter[str]) -> list[Choice]:
    picked: list[Choice] = []
    reserved = amount // 3
    for item in items:
        if len(picked) >= reserved:
            break
        if any(counts[t] < POOR_THEME for t in item.themes):
            picked.append(item)
            counts.update(item.themes)  # o tema deixa de ser carente assim que se enche
    codes = {c.code for c in picked}
    for item in items:
        if len(picked) >= amount:
            break
        if item.code not in codes:
            picked.append(item)
            counts.update(item.themes)
    return picked
