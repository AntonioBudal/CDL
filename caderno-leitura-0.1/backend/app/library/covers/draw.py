"""Desenha a capa (spec 134) com o Pillow: tecido, ornamento, moldura e cartela. Mesma ficha, mesma imagem."""
from __future__ import annotations

import math
import random
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

from app.library.covers.ornaments import ORNAMENTS
from app.library.covers.palette import clamp, fraction, palette

GARAMOND = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "EBGaramond.ttf"
WINDOWS_FONTS = Path("C:/Windows/Fonts")
# Só entram quando a EB Garamond não tem algum caractere do texto.
FALLBACKS = ("simsun.ttc", "msyh.ttc", "malgun.ttf", "times.ttf")
LANGUAGES = ("pt", "en", "fr", "es", "de", "it", "ru", "el")
CENTER, PLATE_WIDTH, TEXT_WIDTH = (104, 150), 130, 112
TITLE_SIZES = ((21, 2), (17.2, 3), (14.4, 4), (12, 6))
AUTHOR_SIZES = ((9.4, 2), (8, 3))
TRACKING = 0.13
SMALL = 300  # abaixo desta largura, o ornamento é o simplificado


@dataclass(frozen=True)
class CoverData:
    title: str
    author: str
    area: str
    language: str
    year: int  # já com o valor de reserva
    pages: int | None


# ------------------------------------------------------------------------------------------------ texto

def _is_arabic(text: str) -> bool:
    return any("\u0600" <= c <= "\u08ff" or "\ufb50" <= c <= "\ufdff" or "\ufe70" <= c <= "\ufeff" for c in text)


def _is_hebrew(text: str) -> bool:
    return any("\u0590" <= c <= "\u05ff" for c in text)


@lru_cache(maxsize=64)
def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(path, size)
    if path == str(GARAMOND):
        font.set_variation_by_axes([500])
    return font


@lru_cache(maxsize=4096)
def _has(path: str, char: str) -> bool:
    font = _font(path, 40)
    return bytes(font.getmask(char)) != bytes(font.getmask("\U0010fffe"))


def font_for(text: str) -> str | None:
    """Fonte que tem todos os caracteres, ou ``None``: aí a cartela fica sem texto, nunca com quadrados."""
    if _is_arabic(text):  # as letras sairiam soltas: o Pillow daqui não as liga
        return None
    chars = {c for c in text if not c.isspace()}
    for path in (GARAMOND, *(WINDOWS_FONTS / name for name in FALLBACKS)):
        if path.is_file() and all(_has(str(path), c) for c in chars):
            return str(path)
    return None


def capitals(text: str) -> str:
    """Caixa alta. O grego em maiúsculas não leva acento."""
    if any("\u0370" <= c <= "\u03ff" or "\u1f00" <= c <= "\u1fff" for c in text):
        text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c) or c == "\u0308")
        text = unicodedata.normalize("NFC", text)
    return text.upper()


def _wide(char: str) -> bool:
    return "\u2e80" <= char <= "\u9fff" or "\uac00" <= char <= "\ud7af" or "\uf900" <= char <= "\ufaff"


@dataclass
class Block:
    path: str
    size: float
    lines: list[str]
    tracking: float
    leading: float

    def width(self, text: str, scale: float) -> float:
        size = max(1, round(self.size * scale))
        return _font(self.path, size).getlength(text) + self.tracking * size * max(0, len(text) - 1)


def _wrap(block: Block, text: str, scale: float, *, split: bool) -> list[str] | None:
    limit = TEXT_WIDTH * scale
    pieces: list[tuple[str, str]] = []  # (separador, pedaço)
    for word in text.split():
        for i, piece in enumerate(list(word) if any(_wide(c) for c in word) else [word]):
            pieces.append(("" if i else " ", piece))
    lines = [""]
    for separator, piece in pieces:
        candidate = lines[-1] + separator + piece if lines[-1] else piece
        if block.width(candidate, scale) <= limit:
            lines[-1] = candidate
            continue
        if lines[-1]:
            lines.append("")
        for char in piece:
            if lines[-1] and block.width(lines[-1] + char, scale) > limit:
                if not split:
                    return None
                lines.append("")
            lines[-1] += char
    return lines


def fit(text: str, sizes: tuple[tuple[float, int], ...], scale: float, tracking: float = 0, leading: float = 1.15) -> Block | None:
    """Maior corpo em que o texto cabe. No limite, corta com reticências."""
    path = font_for(text)
    if path is None or not text.strip():
        return None
    for size, most in sizes:
        block = Block(path, size, [], tracking, leading)
        lines = _wrap(block, text, scale, split=False)
        if lines is not None and len(lines) <= most:
            block.lines = lines
            return block
    block.lines = _wrap(block, text, scale, split=True) or []
    if len(block.lines) > most:
        last = block.lines[most - 1]
        while last and block.width(last.rstrip() + "…", scale) > TEXT_WIDTH * scale:
            last = last[:-1]
        block.lines = [*block.lines[:most - 1], last.rstrip(" ,;:.") + "…"]
    return block


def _write(draw: ImageDraw.ImageDraw, block: Block, top: float, scale: float, color) -> None:
    size = max(1, round(block.size * scale))
    font = _font(block.path, size)
    for i, line in enumerate(block.lines):
        shown = line[::-1] if _is_hebrew(line) else line
        x = CENTER[0] * scale - block.width(shown, scale) / 2
        y = top + (i + 0.78) * block.size * block.leading * scale
        if not block.tracking:
            draw.text((x, y), shown, font=font, fill=color, anchor="ls")
            continue
        for char in shown:
            draw.text((x, y), char, font=font, fill=color, anchor="ls")
            x += font.getlength(char) + block.tracking * size


# ------------------------------------------------------------------------------------------------ capa

def _linen(width: int, height: int) -> Image.Image:
    """Trama de linho em cinza, com semente fixa."""
    source = random.Random(134)
    weft = Image.frombytes("L", (width // 12, height), source.randbytes(width // 12 * height)).resize((width, height), Image.Resampling.BILINEAR)
    warp = Image.frombytes("L", (width, height // 12), source.randbytes(width * (height // 12))).resize((width, height), Image.Resampling.BILINEAR)
    return ImageChops.multiply(weft, warp).point([min(255, v * 2) for v in range(256)])


def _outline(draw: ImageDraw.ImageDraw, box: tuple[float, float, float, float], scale: float, width: float, color) -> None:
    draw.rectangle([round(v * scale) for v in box], outline=color, width=max(1, round(width * scale)))


def draw_cover(data: CoverData, width: int) -> Image.Image:
    over = 3 if width < SMALL else 2 if width <= 800 else 1
    scale, size = width * over / 200, (width * over, width * over * 3 // 2)
    fine = width >= SMALL
    colors = palette(data.area, data.year, data.author, data.title)
    density = clamp(math.log2(max(data.pages, 1) / 20) / 6.7, 0, 1) if data.pages else 0.5
    base = data.language.split("-")[0].lower()
    rhythm = LANGUAGES.index(base) if base in LANGUAGES else int(fraction(base) * 8)

    image = Image.new("RGB", size, colors.cloth)
    mask = Image.new("L", size, 0)
    pen, stroke = ImageDraw.Draw(mask), max(1, round((0.6 if fine else 0.8) * scale))
    for line in ORNAMENTS[data.area](density, rhythm, fraction(data.title), fine):
        pen.line([(x * scale, y * scale) for x, y in line], fill=153, width=stroke)  # 60 %
    window = Image.new("L", size, 0)
    ImageDraw.Draw(window).rectangle([round(v * scale) for v in (24, 18, 184, 282)], fill=255)
    offset = round(0.6 * scale)
    image.paste(colors.groove, mask=ImageChops.multiply(ImageChops.offset(mask, offset, offset), window))
    image.paste(colors.relief, mask=ImageChops.multiply(mask, window))

    linen = _linen(width, width * 3 // 2).resize(size, Image.Resampling.NEAREST)
    image = Image.blend(image, Image.merge("RGB", (linen, linen, linen)), 0.05)
    draw = ImageDraw.Draw(image)
    _outline(draw, (17, 11, 191, 289), scale, 1, colors.brass)
    _outline(draw, (21, 15, 187, 285), scale, 0.5, colors.brass)
    joint = tuple(round(v * 0.78) for v in colors.cloth)
    draw.rectangle((0, 0, round(7 * scale), size[1]), fill=joint)
    draw.rectangle((round(8 * scale), 0, round(9 * scale), size[1]), fill=colors.groove)
    _plate(draw, data, colors, scale)
    return image if over == 1 else image.resize((width, width * 3 // 2), Image.Resampling.LANCZOS)


def _plate(draw: ImageDraw.ImageDraw, data: CoverData, colors, scale: float) -> None:
    title = fit(data.title, TITLE_SIZES, scale)
    author = fit(capitals(data.author), AUTHOR_SIZES, scale, TRACKING, 1.35) if title else None
    heights = [len(b.lines) * b.size * b.leading if b else 0 for b in (title, author)]
    gap = 14 if author else 0
    inside = sum(heights) + gap if title else 40
    half, x = max(26, inside / 2 + 12), CENTER[0]
    top = CENTER[1] - half
    box = (x - PLATE_WIDTH / 2, top, x + PLATE_WIDTH / 2, CENTER[1] + half)
    draw.rectangle([round(v * scale) for v in box], fill=colors.cloth)
    _outline(draw, box, scale, 0.7, colors.brass)
    _outline(draw, (box[0] + 3.5, box[1] + 3.5, box[2] - 3.5, box[3] - 3.5), scale, 0.5, colors.brass)
    if title is None:  # florão no lugar do texto
        for r in (15, 9, 3):
            draw.polygon([(round((x + a * r) * scale), round((CENTER[1] + b * r) * scale))
                          for a, b in ((0, -1), (0.7, 0), (0, 1), (-0.7, 0))], outline=colors.brass, width=max(1, round(0.7 * scale)))
        return
    start = CENTER[1] - inside / 2
    _write(draw, title, start * scale, scale, colors.ivory)
    if author:
        middle = start + heights[0] + 6
        draw.line([(round((x - 14) * scale), round(middle * scale)), (round((x + 14) * scale), round(middle * scale))],
                  fill=colors.brass, width=max(1, round(0.6 * scale)))
        _write(draw, author, (start + heights[0] + gap) * scale, scale, colors.brass)
