"""Do estilo de cada livro para poucas classes nossas (spec 136, decisão 3).

O modo leitura não usa o CSS do livro: ele briga com a letra e a cor escolhidas por quem lê. Mas é nele que está o que é verso, fala
centralizada ou itálico, e os nomes das classes mudam de livro para livro. Aqui as regras simples são lidas, aplicadas à árvore e
traduzidas para classes ``lt-*``, que ``BookText.vue`` desenha.
"""
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass

from app.library.collector.clean import HEADINGS, Node, text_of

PAGE_CLASS = re.compile(r"page[-_]?(?:num(?:ber)?|no)s?$", re.I)
PAGE_TEXT = re.compile(r"\W*(?:p(?:ag|g)?\.?\s*)?(?:\d{1,4}[a-z]?|[ivxlc]{1,8})\W*", re.I)
_COMPOUND = re.compile(r"([a-z][a-z0-9]*|\*)?((?:[.#][\w-]+)*)", re.I)
_LENGTH = re.compile(r"(-?\d*\.?\d+)\s*(em|rem|ex|%|px|pt|)$")
_UNIT_EM = {"em": 1.0, "rem": 1.0, "ex": 0.5, "%": 0.2, "px": 1 / 16, "pt": 1 / 12, "": 0.0}
_SIZES = {"xx-small": 0.6, "x-small": 0.7, "small": 0.85, "smaller": 0.85, "medium": 1.0, "large": 1.2, "larger": 1.2,
          "x-large": 1.5, "xx-large": 2.0}
_BLOCKY = {"p", "div", "li", "blockquote", "section", "center", "dd", "dt", "address", "pre"}
_USED = {"text-align", "font-style", "font-weight", "font-variant", "text-decoration", "letter-spacing", "font-size", "display",
         "visibility", "position", "margin-left", "padding-left", "margin-top", "margin-bottom", "text-indent"}
MAX_LEVEL = 8

Compound = tuple[str, frozenset[str], str]  # marca, classes, id


@dataclass(frozen=True)
class Rule:
    selector: tuple[Compound, ...]
    weight: tuple[int, int, int, int]
    values: dict[str, str]


def _em(value: str) -> float | None:
    found = _LENGTH.match(value.strip())
    return float(found[1]) * _UNIT_EM[found[2]] if found else None


def declarations(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for item in text.split(";"):
        name, colon, value = item.partition(":")
        name, value = name.strip().lower(), re.sub(r"\s*!important\s*$", "", value.strip().lower())
        if not colon or not value:
            continue
        if name in ("margin", "padding"):
            sides = value.split()
            if len(sides) <= 4:
                top, right, bottom, left = (sides * 4)[:4] if len(sides) in (1, 2, 4) else (*sides, sides[1])
                del right
                result.update({f"{name}-top": top, f"{name}-bottom": bottom, f"{name}-left": left})
        elif name in _USED:
            result[name] = value
    return {k: v for k, v in result.items() if k in _USED}


def _selector(text: str) -> tuple[Compound, ...] | None:
    """Só o que dá para conferir sem dúvida: marca, classe, id e descendência."""
    if re.search(r"[:\[+~]", text):
        return None
    parts = []
    for piece in text.replace(">", " ").split():
        found = _COMPOUND.fullmatch(piece)
        if not found:
            return None
        names = re.findall(r"([.#])([\w-]+)", found[2])
        parts.append(((found[1] or "*").lower(), frozenset(n for k, n in names if k == "."),
                      next((n for k, n in names if k == "#"), "")))
    return tuple(parts) or None


def _without_at_rules(css: str) -> str:
    """Tira ``@media`` e afins inteiros, além dos comentários: valem para impressão ou para aparelhos antigos."""
    css = re.sub(r"/\*.*?\*/", " ", css, flags=re.S)
    output, position = [], 0
    for found in re.finditer(r"@[\w-]+[^{;]*[{;]", css):
        if found.start() < position:
            continue
        output.append(css[position:found.start()])
        position = found.end()
        if found[0].endswith("{"):
            depth = 1
            while depth and position < len(css):
                depth += {"{": 1, "}": -1}.get(css[position], 0)
                position += 1
    output.append(css[position:])
    return "".join(output)


def parse_rules(css: str) -> list[Rule]:
    rules: list[Rule] = []
    for order, found in enumerate(re.finditer(r"([^{}]+)\{([^{}]*)\}", _without_at_rules(css))):
        values = declarations(found[2])
        if not values:
            continue
        for text in found[1].split(","):
            selector = _selector(text)
            if selector and selector[-1][0] not in ("body", "html", "main"):
                weight = (sum(bool(c[2]) for c in selector), sum(len(c[1]) for c in selector), sum(c[0] != "*" for c in selector), order)
                rules.append(Rule(selector, weight, values))
    return rules


class StyleReader:
    def __init__(self, css: str) -> None:
        # Pela última parte do seletor: cada elemento só é comparado com as regras que podem valer para ele.
        self._by_class: dict[str, list[Rule]] = defaultdict(list)
        self._by_id: dict[str, list[Rule]] = defaultdict(list)
        self._by_tag: dict[str, list[Rule]] = defaultdict(list)
        for rule in parse_rules(css):
            tag, classes, identity = rule.selector[-1]
            if identity:
                self._by_id[identity].append(rule)
            elif classes:
                self._by_class[min(classes)].append(rule)
            else:
                self._by_tag[tag].append(rule)

    @staticmethod
    def _fits(compound: Compound, node: Node, classes: frozenset[str]) -> bool:
        tag, wanted, identity = compound
        return tag in ("*", node.tag) and wanted <= classes and (not identity or node.attrs.get("id") == identity)

    def values(self, node: Node, classes: frozenset[str], ancestors: list[tuple[Node, frozenset[str]]]) -> dict[str, str]:
        rules = [*self._by_tag["*"], *self._by_tag[node.tag], *self._by_id[node.attrs.get("id", "")]]
        for name in classes:
            rules += self._by_class[name]
        matched = []
        for rule in rules:
            if not self._fits(rule.selector[-1], node, classes):
                continue
            wanted = len(rule.selector) - 2
            for ancestor, names in reversed(ancestors):
                if wanted < 0:
                    break
                wanted -= self._fits(rule.selector[wanted], ancestor, names)
            if wanted < 0:
                matched.append(rule)
        result: dict[str, str] = {}
        for rule in sorted(matched, key=lambda r: r.weight):
            result.update(rule.values)
        result.update(declarations(node.attrs.get("style", "")))
        return result


def _classes(node: Node, own: frozenset[str], values: dict[str, str], centered: bool, slanted: bool) -> list[str]:
    result: list[str] = []
    text = None
    if any(PAGE_CLASS.search(name) for name in own) or values.get("position") == "absolute":
        text = text_of(node)
        if len(text) < 40 and (not text.strip() or PAGE_TEXT.fullmatch(text.strip())):
            return ["lt-pg"]
    if values.get("display") == "none" or values.get("visibility") == "hidden":
        return ["lt-oculto"]
    align = values.get("text-align") or node.attrs.get("align", "").lower() or ("center" if node.tag == "center" else "")
    if align in ("center", "-webkit-center"):
        result.append("lt-c")
    elif align in ("right", "end"):
        result.append("lt-d")
    elif align in ("left", "justify", "start") and centered:
        result.append("lt-e")
    style = values.get("font-style", "")
    if style in ("italic", "oblique"):
        result.append("lt-i")
    elif style == "normal" and (slanted or node.tag in ("i", "em", "cite", "address", "dfn", "var")):
        result.append("lt-n")
    weight = values.get("font-weight", "")
    if weight in ("bold", "bolder") or weight.isdigit() and int(weight) >= 600:
        result.append("lt-b")
    if "small-caps" in values.get("font-variant", ""):
        result.append("lt-sc")
    if "underline" in values.get("text-decoration", "") and node.tag != "a":
        result.append("lt-u")
    if (_em(values.get("letter-spacing", "")) or 0) >= 0.08:
        result.append("lt-g")
    if node.tag not in HEADINGS and (size := values.get("font-size")):
        ratio = _SIZES.get(size) or (float(size[:-1]) / 100 if re.fullmatch(r"\d+\.?\d*%", size) else _em(size)) or 1.0
        if ratio >= 1.15:
            result.append("lt-gr")
        elif ratio <= 0.92:
            result.append("lt-pq")
    if values.get("display") == "block" and node.tag not in _BLOCKY:
        result.append("lt-bl")
    if node.tag in _BLOCKY or "lt-bl" in result or node.tag == "span":
        left = (_em(values.get("margin-left", "")) or 0) + (_em(values.get("padding-left", "")) or 0)
        first = _em(values.get("text-indent", "")) or 0
        if first < 0 and node.tag != "span":
            left += first
            result.append("lt-pd")
        level = min(MAX_LEVEL, round(left))
        if level >= 1 and not {"lt-c", "lt-d"} & set(result):
            result.append(f"lt-m{level}")
    if node.tag in _BLOCKY:
        top, bottom = _em(values.get("margin-top", "")), _em(values.get("margin-bottom", ""))
        if node.tag == "p" and top is not None and bottom is not None and top <= 0.3 and bottom <= 0.3:
            result.append("lt-j")
            if (_em(values.get("text-indent", "")) or 0) > 0:
                result.append("lt-ri")
        elif top is not None and top >= (0.75 if node.tag == "div" else 1.6):
            result.append("lt-es")
    return result


def translate_styles(root: Node, css: str) -> None:
    """Troca ``class``, ``style`` e atributos de aparência por classes ``lt-*``, em toda a árvore."""
    reader = StyleReader(css)
    done: list[tuple[Node, str]] = []
    ancestors: list[tuple[Node, frozenset[str]]] = []
    # Pilha própria: um livro com marcas nunca fechadas pode ter milhares de níveis.
    stack: list[tuple[Node, bool, bool] | None] = [(root, False, False)]
    while stack:
        item = stack.pop()
        if item is None:
            ancestors.pop()
            continue
        node, centered, slanted = item
        own = frozenset(node.attrs.get("class", "").split())
        names = _classes(node, own, reader.values(node, own, ancestors), centered, slanted)
        done.append((node, " ".join(dict.fromkeys(names))))
        inside_center = "lt-c" in names or centered and not {"lt-e", "lt-d"} & set(names)
        inside_italic = "lt-i" in names or slanted and "lt-n" not in names
        ancestors.append((node, own))
        stack.append(None)
        stack.extend((c, inside_center, inside_italic) for c in reversed(node.children) if isinstance(c, Node))
    # Só no fim: até aqui os seletores de descendência ainda olhavam as classes do livro.
    for node, names in done:
        for name in ("class", "style"):
            node.attrs.pop(name, None)
        if names:
            node.attrs["class"] = names
