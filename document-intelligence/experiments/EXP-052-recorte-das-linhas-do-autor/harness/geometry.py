"""EXP-052 — geometria pura dos polígonos de linha (sem numpy): ordem dos 4 pontos, tamanho do
retângulo endireitado e fração do polígono dentro do retângulo reto."""

from __future__ import annotations

import math


def order_quad(points: list) -> list[tuple]:
    """Em cima à esquerda, em cima à direita, embaixo à direita, embaixo à esquerda (y para baixo).
    Ordena por ângulo em volta do centro e começa no ponto de menor x + y."""
    pts = [tuple(p) for p in points]
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    pts.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    start = min(range(len(pts)), key=lambda i: (pts[i][0] + pts[i][1], pts[i][0]))
    return pts[start:] + pts[:start]


def rect_size(quad: list) -> tuple[int, int]:
    """Largura = maior entre o lado de cima e o de baixo; altura = maior entre os laterais."""
    tl, tr, br, bl = order_quad(quad)
    width = max(math.dist(tl, tr), math.dist(bl, br))
    height = max(math.dist(tl, bl), math.dist(tr, br))
    return max(1, round(width)), max(1, round(height))


def area(points: list) -> float:
    n = len(points)
    return (
        abs(
            sum(
                points[i][0] * points[(i + 1) % n][1] - points[(i + 1) % n][0] * points[i][1]
                for i in range(n)
            )
        )
        / 2
    )


def fill_ratio(points: list) -> float:
    """Área do polígono ÷ área do retângulo reto em volta dele (em coordenadas contínuas)."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    box = (max(xs) - min(xs)) * (max(ys) - min(ys))
    return round(area(points) / box, 4) if box else 0.0


def top_slope_degrees(quad: list) -> float:
    tl, tr, _, _ = order_quad(quad)
    return round(math.degrees(math.atan2(tr[1] - tl[1], tr[0] - tl[0])), 2)
