"""EXP-053 — polígono de linha estendido para cima e para baixo (geometria pura, sem numpy). Usa a
ordem dos pontos do EXP-052."""

from __future__ import annotations

import importlib.util
from pathlib import Path

_GEO052 = (
    Path(__file__).resolve().parents[2] / "EXP-052-recorte-das-linhas-do-autor/harness/geometry.py"
)
_spec = importlib.util.spec_from_file_location("exp052_geometry", _GEO052)
geo052 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(geo052)
order_quad = geo052.order_quad
rect_size = geo052.rect_size


def expand_quad(quad: list, p: float) -> list[tuple]:
    """Estende os lados esquerdo e direito por ``p`` da própria altura, para cima e para baixo.
    Devolve em cima à esquerda, em cima à direita, embaixo à direita, embaixo à esquerda."""
    tl, tr, br, bl = order_quad(quad)

    def move(point, vector, k):
        x, y = point[0] + k * vector[0], point[1] + k * vector[1]
        return (int(x) if x == int(x) else x, int(y) if y == int(y) else y)

    left = (bl[0] - tl[0], bl[1] - tl[1])
    right = (br[0] - tr[0], br[1] - tr[1])
    return [move(tl, left, -p), move(tr, right, -p), move(br, right, p), move(bl, left, p)]
