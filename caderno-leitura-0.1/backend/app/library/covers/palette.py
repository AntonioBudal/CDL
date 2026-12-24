"""Cores das capas (spec 134): pigmentos de encadernação em OKLCH, sempre com contraste de 7:1 no texto."""
from __future__ import annotations

import math
from dataclasses import dataclass

RGB = tuple[int, int, int]
MIN_CONTRAST = 7.0
NEUTRAL_YEAR = 1800
SLATE = "ardosia"
# Faixa de matiz de cada pigmento, em graus.
PIGMENTS = {"bordo": (15, 30), "sepia": (55, 75), "verde": (140, 160), "azul": (240, 260), SLATE: (240, 260)}
# A ordem vale para livro com mais de uma área (FR-004).
AREAS = {
    "religiao": SLATE, "filosofia": "azul", "ciencias": "verde", "saude": "verde", "psicologia": SLATE, "artes": "bordo",
    "literatura": "bordo", "historia": "sepia", "geografia-viagens": "azul", "sociedade": "sepia", "linguas": "bordo",
    "tecnica": "verde", "referencia": SLATE,
}
DEFAULT_AREA = "referencia"


@dataclass(frozen=True)
class Tone:
    lightness: float
    chroma: float
    hue: float


@dataclass(frozen=True)
class Palette:
    tone: Tone
    cloth: RGB
    ivory: RGB
    brass: RGB
    groove: RGB
    relief: RGB


def clamp(value: float, low: float, high: float) -> float:
    return min(high, max(low, value))


def fraction(text: str) -> float:
    """Número entre 0 e 1 que só depende do texto (FNV-1a com mistura final)."""
    h = 2166136261
    for char in text:
        h = (h ^ ord(char)) * 16777619 & 0xFFFFFFFF
    h ^= h >> 15
    h = h * 2246822507 & 0xFFFFFFFF
    h ^= h >> 13
    return h / 2**32


def _linear(tone: Tone) -> tuple[float, float, float]:
    a, b = tone.chroma * math.cos(math.radians(tone.hue)), tone.chroma * math.sin(math.radians(tone.hue))
    x = (tone.lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    y = (tone.lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    z = (tone.lightness - 0.0894841775 * a - 1.291485548 * b) ** 3
    return (4.0767416621 * x - 3.3077115913 * y + 0.2309699292 * z,
            -1.2684380046 * x + 2.6097574011 * y - 0.3413193965 * z,
            -0.0041960863 * x - 0.7034186147 * y + 1.707614701 * z)


def to_rgb(tone: Tone) -> RGB:
    """sRGB de 8 bits. Fora da gama, perde croma e mantém luz e matiz."""
    linear = _linear(tone)
    while tone.chroma > 0 and any(v < -0.0005 or v > 1.0005 for v in linear):
        tone = Tone(tone.lightness, max(0.0, tone.chroma - 0.002), tone.hue)
        linear = _linear(tone)
    r, g, b = (round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
               for v in (clamp(v, 0, 1) for v in linear))
    return r, g, b


def contrast(one: RGB, other: RGB) -> float:
    def luminance(color: RGB) -> float:
        r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in color))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((luminance(one), luminance(other)))
    return (high + 0.05) / (low + 0.05)


def _ink(cloth: RGB, lightness: float, chroma: float) -> RGB:
    """Clareia só até alcançar o contraste mínimo."""
    ink = to_rgb(Tone(lightness, chroma, 85))
    while contrast(ink, cloth) < MIN_CONTRAST and lightness < 0.97:
        lightness += 0.01
        ink = to_rgb(Tone(lightness, chroma, 85))
    return ink


def effective_year(year: int | None, birth: int | None = None, death: int | None = None) -> int:
    if year is not None:
        return year
    if birth is not None:
        return birth + 40 if death is None else min(birth + 40, death)
    return NEUTRAL_YEAR if death is None else death - 20


def palette(area: str, year: int, author: str, title: str) -> Palette:
    pigment = AREAS[area]
    low, high = PIGMENTS[pigment]
    age = clamp((year - 1500) / 450, 0, 1)
    hue = clamp((low + high) / 2 + 16 * (fraction(author) - 0.5), low, high)
    chroma = 0.012 if pigment == SLATE else 0.035 + 0.035 * age
    tone = Tone(clamp(0.225 + 0.095 * age + 0.03 * (fraction(title) - 0.5), 0.20, 0.36), chroma, hue)
    cloth = to_rgb(tone)
    return Palette(
        tone, cloth, _ink(cloth, 0.92, 0.02), _ink(cloth, 0.80, 0.08),
        to_rgb(Tone(tone.lightness - 0.10, chroma * 0.7, hue)), to_rgb(Tone(tone.lightness + 0.20, chroma + 0.012, hue)),
    )
