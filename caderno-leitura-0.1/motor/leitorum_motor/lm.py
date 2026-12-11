"""Modelo de língua de caracteres e busca em feixe (feature 124). Python puro, sem dependência nova.

Cópia da decodificação medida no ``document-intelligence/``: ``CharLM`` (EXP-057, Witten-Bell), busca em
feixe por prefixos com pontuação ``log P_ctc + α·log P_lm + β·tamanho`` (EXP-057/058) e escolha por linha
entre modelos (EXP-058), com os parâmetros escolhidos no EXP-059.

Formato ``leitorum-lm/1`` (gzip, UTF-8): primeira linha ``leitorum-lm/1<TAB>order=N<TAB>alphabet=M``; depois
uma linha ``n-grama<TAB>contagem`` por n-grama. Sem pickle e sem código executável.
"""

from __future__ import annotations

import gzip
import io
import math
from pathlib import Path

FORMAT = "leitorum-lm/1"
BOS = "\x02"
NEG = -math.inf


class FormatError(ValueError):
    """Arquivo de modelo de língua fora do formato ou de outro alfabeto."""


class CharLM:
    """Probabilidade de uma letra dado o contexto, interpolada por Witten-Bell até a uniforme."""

    def __init__(self, order: int, alphabet_size: int, counts: dict[str, int]) -> None:
        self.order = order
        self._floor = 1 / alphabet_size
        self.counts = counts
        self.stats: dict[str, list[int]] = {}  # contexto → [total, tipos]
        for key, count in counts.items():
            stat = self.stats.setdefault(key[:-1], [0, 0])
            stat[0] += count
            stat[1] += 1
        self._cache: dict[tuple[str, str], float] = {}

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


def alphabet_size(characters: list[str]) -> int:
    """Tamanho do alfabeto do modelo de língua: os símbolos do leitor sem o branco."""
    return len(set(characters[1:]))


def load(path: str | Path, expected_alphabet: int) -> CharLM:
    """Carrega um ``.lm.gz``; levanta ``FormatError`` se o arquivo, o cabeçalho ou o alfabeto não conferirem."""
    try:
        return _load(path, expected_alphabet)
    except FormatError:
        raise
    except (OSError, EOFError, KeyError, ValueError, UnicodeDecodeError) as error:
        raise FormatError("arquivo de modelo de língua ilegível") from error


def _load(path: str | Path, expected_alphabet: int) -> CharLM:
    with gzip.open(path, "rt", encoding="utf-8", newline="\n") as handle:
        header = handle.readline().rstrip("\n").split("\t")
        if len(header) != 3 or header[0] != FORMAT:
            raise FormatError("cabeçalho inválido")
        fields = dict(item.split("=", 1) for item in header[1:])
        order, size = int(fields["order"]), int(fields["alphabet"])
        if size != expected_alphabet:
            raise FormatError("alfabeto diferente do leitor")
        counts: dict[str, int] = {}
        for line in handle:
            key, _, count = line.rstrip("\n").rpartition("\t")
            if not key:
                raise FormatError("linha inválida")
            counts[key] = int(count)
    return CharLM(order, size, counts)


def dump(path: str | Path, order: int, alphabet: int, counts: dict[str, int]) -> None:
    """Grava no formato ``leitorum-lm/1`` (usado pela exportação e pelos testes).

    O gzip sai sem nome nem data no cabeçalho, para o mesmo modelo dar sempre o mesmo SHA-256.
    """
    for key in counts:
        if "\t" in key or "\n" in key:
            raise FormatError("n-grama com tabulação ou quebra de linha")
    with open(path, "wb") as raw, gzip.GzipFile(
        filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0
    ) as zipped, io.TextIOWrapper(zipped, encoding="utf-8", newline="\n") as handle:
        handle.write(f"{FORMAT}\torder={order}\talphabet={alphabet}\n")
        for key, count in counts.items():
            handle.write(f"{key}\t{count}\n")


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
    """Busca em feixe sobre colunas ``(p_branco, [(letra, p), ...])``; devolve ``(leitura, pontuação)``."""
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


def select(frames, lms: dict, alpha: float, beta: float, width: int) -> tuple[str, str]:
    """Decodifica com cada modelo e fica com a leitura de maior pontuação (empate: o primeiro).

    Devolve ``(leitura, chave do modelo escolhido)``.
    """
    best_text, best_key, best_score = "", "", NEG
    for key, model in lms.items():
        text, score = prefix_beam_scored(frames, model, alpha, beta, width)
        if not best_key or score > best_score:
            best_text, best_key, best_score = text, key, score
    return best_text, best_key
