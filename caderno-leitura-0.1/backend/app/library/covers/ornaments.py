"""Ornamentos das capas (spec 134): linhas em unidades de 200 x 300, com centro em (104, 150).

Cada função recebe ``d`` (densidade, pelas páginas), ``rhythm`` (0 a 7, pela língua), ``s`` (0 a 1, pelo título) e
``fine`` (falso na miniatura, que leva menos traços).
"""
from __future__ import annotations

import math
from collections.abc import Callable, Iterable

Point = tuple[float, float]
Lines = list[list[Point]]
X, Y = 104.0, 150.0
TURN = 2 * math.pi


def at(radius: float, angle: float, x: float = X, y: float = Y) -> Point:
    """Ponto no círculo, com o ângulo a partir do alto."""
    return x + radius * math.sin(angle), y - radius * math.cos(angle)


def curve(f: Callable[[float], Point], steps: int) -> list[Point]:
    return [f(i / steps) for i in range(steps + 1)]


def circle(x: float, y: float, r: float) -> list[Point]:
    return curve(lambda u: at(r, u * TURN, x, y), max(24, int(r * 1.6)))


def ellipse(x: float, y: float, rx: float, ry: float, tilt: float) -> list[Point]:
    c, s = math.cos(tilt), math.sin(tilt)

    def point(u: float) -> Point:
        a, b = rx * math.cos(u * TURN), ry * math.sin(u * TURN)
        return x + a * c - b * s, y + a * s + b * c
    return curve(point, 96)


def ticks(radius: float, count: int, size: float, every: int) -> Lines:
    return [[at(radius, i * TURN / count), at(radius + (size * 0.5 if i % every else size), i * TURN / count)]
            for i in range(count)]


def mirror(lines: Iterable[list[Point]], *, across: bool = True, down: bool = True) -> Lines:
    """Repete o desenho do quarto superior direito nos outros quartos."""
    result = list(lines)
    if across:
        result += [[(2 * X - x, y) for x, y in line] for line in result]
    if down:
        result += [[(x, 2 * Y - y) for x, y in line] for line in result]
    return result


# ------------------------------------------------------------------------------------------ protótipo aprovado

def guilloche(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    waves, count = 12 + 2 * rhythm if fine else 12, 4 + round(d * 4) if fine else 3
    out: Lines = []
    for j, (radius, depth) in enumerate(((58, 9), (86, 11), (118, 13), (152, 13))):
        for i in range(count):
            def point(u: float, r=radius, a=depth, k=waves + j * 4, p=i * TURN / count) -> Point:
                w = u * TURN
                return at(r + a * math.cos(k * w + p) * (0.75 + 0.25 * math.cos(4 * w)), w)
            out.append(curve(point, 420))
        out.append(circle(X, Y, radius + depth + 2))
    return out


def armillary(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    rings = 5 + round(d * 5) if fine else 4
    out = [circle(X, Y, 48 + i * 108 / rings) for i in range(rings)]
    bands, tilt = (3 + rhythm % 3 if fine else 2), math.radians(15 + round(s * 20))
    for i in range(1, bands + 1):
        out += [ellipse(X, Y, 80, 80 * i / (bands + 1), sign * tilt + math.pi / 2) for sign in (1, -1)]
    out += [circle(X, Y, 80), circle(X, Y, 86), circle(X, Y - 80, 40), circle(X, Y + 80, 40)]
    out += ticks(80, 72 if fine else 36, 6, 6)
    sides = 3 + rhythm % 4
    corners = [at(142, i * TURN / sides) for i in range(sides)]
    for i, corner in enumerate(corners):
        out += [[corner, corners[(i + 1) % sides]], [(X, Y), corner]]
    return out


def portolan(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    nodes = [at(80, i * TURN / 16) for i in range(16)]
    out = [circle(X, Y, 80), circle(X, Y, 84)]
    for j in range(1, (2 + round(d * 3) if fine else 2) + 1):
        for i, (ax, ay) in enumerate(nodes):
            bx, by = nodes[(i + j * 2 + 1) % 16]
            dx, dy = 2 * (bx - ax), 2 * (by - ay)
            out.append([(ax - dx, ay - dy), (bx + dx, by + dy)])
    for x, y in (nodes[0], nodes[8]):
        out += [circle(x, y, 17), circle(x, y, 14)]
        for g in range(8):
            w = g * TURN / 8
            out.append([at(3, w - TURN / 16, x, y), at(10 if g % 2 else 14, w, x, y), at(3, w + TURN / 16, x, y)])
    if fine:
        step = 22 + rhythm
        out += [[(X + i * step, 0), (X + i * step, 300)] for i in range(-6, 6)]
        out += [[(0, Y + i * step), (200, Y + i * step)] for i in range(-7, 8)]
    return out


def spiral(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    arms, growth = 10 + round(d * 8) if fine else 8, math.log((1 + math.sqrt(5)) / 2) / (math.pi / 2)
    span, out = math.log(5) / growth, []
    for sign, count in ((1, arms), (-1, arms + 3 + rhythm % 4 if fine else arms + 3)):
        for i in range(count):
            out.append(curve(lambda u, g=sign, p=i * TURN / count: at(
                34 * math.exp(growth * u * span), g * u * span + p + s), 60))
    for i, radius in enumerate((62, 92, 124, 156)):
        out += [circle(X, Y, radius), circle(X, Y, radius + 4)]
        if fine:
            out += ticks(radius, 48 + i * 24, 4, 6)
    return out


def rose_window(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    petals, foils = ((8, 10, 12, 16)[rhythm % 4], 3 + round(d * 2)) if fine else (8, 0)
    out = [circle(X, Y, 42)]
    for j, distance in enumerate((60, 92, 134)):
        r = distance * math.sin(math.pi / petals)
        for i in range(petals):
            w = (i + (j % 2) / 2) * TURN / petals
            x, y = at(distance, w)
            out += [circle(x, y, r), circle(x, y, r * 0.86), [at(distance + r, w), at(distance + r + 12, w)]]
            out += [circle(*at(r * 0.42, w + k * TURN / foils, x, y), r * 0.36) for k in range(foils)]
        out += [circle(X, Y, distance + r), circle(X, Y, distance + r + 2.5)]
    return out


# ------------------------------------------------------------------------------------------------ áreas novas

def _leaf(x: float, y: float, angle: float, size: float, veins: int) -> Lines:
    tip = at(size, angle, x, y)

    def side(sign: int) -> list[Point]:
        def point(u: float) -> Point:
            px, py = at(size * u, angle, x, y)
            bulge = sign * size * 0.24 * math.sin(math.pi * u ** 0.8)
            return px + bulge * math.cos(angle), py + bulge * math.sin(angle)
        return curve(point, 16)
    out = [side(1), side(-1), [(x, y), tip]]
    for k in range(1, veins + 1):
        u = k / (veins + 1)
        base, reach = at(size * u, angle, x, y), size * 0.2 * math.sin(math.pi * u)
        out += [[base, at(reach, angle + g * 0.9, *base)] for g in (1, -1)]
    return out


def herbarium(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    pairs, veins = (6 + round(d * 3), 2 + rhythm % 3) if fine else (5, 0)
    quarter: Lines = [[(X, Y), (X, 24)]]
    for i in range(pairs):  # haste central
        y = Y - 34 - i * 86 / pairs
        quarter += _leaf(X, y, 0.95 - 0.35 * i / pairs, 25 - 9 * i / pairs, veins)

    def branch(u: float) -> Point:
        return X + 30 + 40 * math.sin(u * 2.2), Y - 126 * u
    quarter.append(curve(branch, 40))
    for i in range(pairs + 1):  # ramo lateral, com folhas dos dois lados
        x, y = branch((i + 0.35) / (pairs + 1.2))
        quarter += _leaf(x, y, (0.95 if i % 2 else -0.75) + 0.2 * (s - 0.5), 19, veins)
    return mirror(quarter)


def labyrinth(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    step = 11 - round(d * 3) if fine else 14
    out: Lines = []
    for i, radius in enumerate(range(44, 168, step)):
        gap = step * 0.55 / radius
        # Portas sempre espelhadas: no eixo, ou em pares dos dois lados dele.
        side = (3 + (i // 2) % (2 + rhythm % 3)) * TURN / 48
        doors = [0.0, TURN / 2] if i % 2 else [side, TURN / 2 - side, TURN / 2 + side, TURN - side]
        for a, b in zip(doors, [*doors[1:], doors[0] + TURN], strict=True):
            a, b = a + gap, b - gap
            for r in (radius, radius + 1.8) if fine else (radius,):
                out.append(curve(lambda u, r=r, p=a, q=b: at(r, p + (q - p) * u), 110))
            out += [[at(radius, w), at(radius + step, w)] for w in (a, b)]
    return out


def arabesque(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    cell = 40 - round(d * 8) if fine else 44
    out: Lines = []
    for i in range(-3, 4):
        for j in range(-5, 6):
            x, y = X + i * cell, Y + j * cell
            out += [circle(x, y, cell * 0.707), circle(x, y, cell * 0.64)]
            if fine:
                petals = 4 + 2 * (rhythm % 3)
                out += [ellipse(*at(cell * 0.17, w, x, y), cell * 0.17, cell * 0.07, w - math.pi / 2)
                        for w in (k * TURN / petals for k in range(petals))]
                out.append(circle(x + cell / 2, y + cell / 2, cell * 0.09))
    return out


def hemispheres(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    lines, radius, out = (5 + round(d * 3) if fine else 4), 60.0, []
    for cy in (84.0, 216.0):
        out += [circle(X, cy, radius), circle(X, cy, radius + 3), circle(X, cy, radius + 8)]
        out += [ellipse(X, cy, radius * math.sin(i * math.pi / 2 / lines), radius, 0) for i in range(1, lines)]
        out += [[(X, cy - radius), (X, cy + radius)], [(X - radius, cy), (X + radius, cy)]]
        for i in range(1, lines):  # paralelos curvos, como nos mapas antigos
            rise = radius * i / lines
            half = math.sqrt(radius ** 2 - rise ** 2)
            for sign in (1, -1):
                out.append(curve(lambda u, h=half, r=rise, g=sign, c=cy: (
                    X + h * (2 * u - 1), c + g * (r - 0.18 * r * (1 - (2 * u - 1) ** 2))), 30))
        if fine:
            out += [[(a - X + X, b - Y + cy) for a, b in line] for line in ticks(radius + 3, 72, 5, 6)]
    for x in (X - 62, X + 62):  # rosas nos cantos e no meio
        for y in (38.0, 262.0):
            points = 8 + 4 * (rhythm % 2)
            out += [circle(x, y, 13)] + [[(x, y), at(13, k * TURN / points, x, y)] for k in range(points)]
    return out


def meander(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    hook = ((0, 4), (0, 0), (4, 0), (4, 2.8), (1.6, 2.8), (1.6, 1.4), (2.8, 1.4))
    bands = ((74, 126), (52, 104), (30, 82)) if fine else ((72, 124), (42, 94))
    out: Lines = []
    for half_w, half_h in bands:
        across = (8 + round(d * 3) if fine else 6) * half_w // 74
        size = 2 * half_w / across
        down = round(2 * half_h / size)
        tall, unit = 2 * half_h / down, size / 5
        for i in range(across):
            for sign in (1, -1):
                out.append([(X - half_w + i * size + a * unit, Y + sign * (half_h - b * unit)) for a, b in hook])
        for i in range(1, down - 1):
            for sign in (1, -1):
                out.append([(X + sign * (half_w - b * unit), Y - half_h + i * tall + a * tall / 5) for a, b in hook])
        for grow in (-4.6 * unit, 0.8 * unit):
            w, h = half_w + grow, half_h + grow
            out.append([(X - w, Y - h), (X + w, Y - h), (X + w, Y + h), (X - w, Y + h), (X - w, Y - h)])
    return out


def letter_construction(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    cell = 52 - round(d * 10) if fine else 52
    out: Lines = []
    for i in range(-2, 3):
        for j in range(-3, 4):
            x, y, h = X + i * cell, Y + j * cell, cell / 2
            out += [[(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h), (x - h, y - h)],
                    [(x - h, y - h), (x + h, y + h)], [(x + h, y - h), (x - h, y + h)], circle(x, y, h)]
            if fine:
                parts = 8 + rhythm % 3
                out += [circle(x, y, h * 0.82), [(x - h, y), (x + h, y)], [(x, y - h), (x, y + h)]]
                out += [circle(x + a * h / 2, y + b * h / 2, h / parts * 2) for a in (1, -1) for b in (1, -1)]
                out += [curve(lambda u, a=a, x=x, y=y, h=h: at(h, a + u * math.pi, x + h * math.cos(a), y + h * math.sin(a)), 24)
                        for a in (0, math.pi)]
    return out


def _gear(x: float, y: float, radius: float, teeth: int, spokes: int, turn: float) -> Lines:
    rim: list[Point] = []
    for i in range(teeth):
        for part, r in ((-0.30, radius - 5), (-0.17, radius), (0.17, radius), (0.30, radius - 5)):
            rim.append(at(r, turn + (i + part) * TURN / teeth, x, y))
    out = [[*rim, rim[0]], circle(x, y, radius - 9), circle(x, y, radius * 0.3), circle(x, y, radius * 0.16)]
    for k in range(spokes):
        w = turn + k * TURN / spokes
        out += [[at(radius * 0.3, w + g * 0.12, x, y), at(radius - 9, w + g * 0.05, x, y)] for g in (1, -1)]
    return out


def gears(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    teeth = 44 + 4 * round(d * 4) if fine else 32
    out = _gear(X, Y, 84, teeth, 12 if fine else 8, 0)
    for sx in (1, -1):
        for sy in (1, -1):
            out += _gear(X + sx * 58, Y + sy * 100, 31, round(teeth * 0.37), 4 + rhythm % 3, math.pi / 4)
    out += [circle(X, Y, 75 - 4 * k) for k in range(1, 4 if fine else 1)]
    out += [_leader for _leader in ([(X, 0), (X, 300)], [(0, Y), (200, Y)])]
    if fine:
        out += [[(X - 200, Y - 345 * g), (X + 200, Y + 345 * g)] for g in (1, -1)]
    return out


def lattice(d: float, rhythm: int, s: float, fine: bool) -> Lines:
    w, out = (28 - round(d * 6) if fine else 32), []
    h = w * 1.45
    slope = h / w
    for i in range(-14, 15):
        for shift in (-1.4, 1.4) if fine else (0,):
            out += [[(X - 150, Y + i * h + shift - g * 150 * slope), (X + 150, Y + i * h + shift + g * 150 * slope)]
                    for g in (1, -1)]
    for i in range(-7, 8):
        for j in range(-8, 9):
            if (i + j) % 2:  # centro de cada losango
                x, y = X + i * w / 2, Y + j * h / 2
                petals = 4 + rhythm % 3 if fine else 0
                out += [circle(*at(w * 0.11, k * TURN / petals, x, y), w * 0.09) for k in range(petals)]
                out.append(circle(x, y, w * (0.05 if fine else 0.12)))
    return out


ORNAMENTS: dict[str, Callable[[float, int, float, bool], Lines]] = {
    "religiao": rose_window, "filosofia": armillary, "ciencias": spiral, "saude": herbarium, "psicologia": labyrinth,
    "artes": arabesque, "literatura": guilloche, "historia": portolan, "geografia-viagens": hemispheres,
    "sociedade": meander, "linguas": letter_construction, "tecnica": gears, "referencia": lattice,
}
