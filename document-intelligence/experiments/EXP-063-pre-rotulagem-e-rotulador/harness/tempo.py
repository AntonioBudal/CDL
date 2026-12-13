"""EXP-063 — modelo de tempo de revisão de uma linha (KLM: Card, Moran e Newell), registrado no §4
da spec antes da medida. Funções puras.

* ver o recorte e o rascunho: M = 1,35 s + 0,05 s por caractere da referência;
* rascunho certo: ``Enter`` (0,28 s);
* rascunho com erro (CER ≤ 50 %): por trecho errado contíguo, apontar (1,1 s) + decidir (1,35 s) +
  0,28 s por tecla; depois ``Enter``. Teclas por trecho: troca = 2 (apagar e digitar), falta = 1
  (digitar), sobra = 1 (apagar);
* rascunho ruim (CER > 50 %): redigitar a linha, 1,35 s + 0,28 s por caractere; depois ``Enter``.
"""

from __future__ import annotations

M, K, P = 1.35, 0.28, 1.1
READ_PER_CHAR = 0.05
RETYPE_ABOVE = 0.5


def _ops(ref: str, hyp: str) -> list[str]:
    """Operações de Levenshtein de ``hyp`` para ``ref``: ``=``, ``S`` (troca), ``I`` (falta em
    ``hyp``), ``D`` (sobra em ``hyp``)."""
    n, m = len(ref), len(hyp)
    d = [list(range(m + 1))] + [[i] + [0] * m for i in range(1, n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(
                d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1])
            )
    ops, i, j = [], n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i][j] == d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            ops.append("=" if ref[i - 1] == hyp[j - 1] else "S")
            i, j = i - 1, j - 1
        elif i > 0 and d[i][j] == d[i - 1][j] + 1:
            ops.append("I")
            i -= 1
        else:
            ops.append("D")
            j -= 1
    return ops[::-1]


def distance(ref: str, hyp: str) -> int:
    return sum(op != "=" for op in _ops(ref, hyp))


def edit_runs(ref: str, hyp: str) -> list[int]:
    """Teclas de cada trecho errado contíguo, na ordem."""
    runs, current = [], 0
    for op in _ops(ref, hyp):
        if op == "=":
            if current:
                runs.append(current)
            current = 0
        else:
            current += 2 if op == "S" else 1
    if current:
        runs.append(current)
    return runs


def line_seconds(ref: str, hyp: str) -> float:
    seconds = M + READ_PER_CHAR * len(ref)
    if hyp == ref:
        return seconds + K
    if distance(ref, hyp) > RETYPE_ABOVE * max(1, len(ref)):
        return seconds + M + K * len(ref) + K
    return seconds + sum(P + M + K * keys for keys in edit_runs(ref, hyp)) + K


def pace(lines: list[dict]) -> float:
    """Linhas limpas por hora (``ref`` e ``hyp`` por linha)."""
    total = sum(line_seconds(x["ref"], x["hyp"]) for x in lines)
    return 3600 * len(lines) / total if total else 0.0


def queue_half(lines: list[dict]) -> list[dict]:
    """Primeira metade da fila: maior confiança (``conf``) primeiro; empate na ordem de entrada."""
    ordered = sorted(lines, key=lambda x: -x["conf"])
    return ordered[: max(1, len(ordered) // 2)] if ordered else []
