"""Modo leitura (spec 136): o HTML guardado pelo coletor, dividido em partes, sem o estilo do livro e limpo de novo.

O resultado fica em ``LEITORUM_LIBRARY_DIR/leitura/``, um arquivo por livro. A pasta pode ser apagada: é refeita na próxima abertura.
"""
from __future__ import annotations

import hashlib
import io
import json
import logging
import os
import re
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from html import escape, unescape
from pathlib import Path
from threading import Lock

from app.library.book_style import translate_styles
from app.library.collector.clean import BLOCKS, HEADINGS, IMAGES, MATH, VOID, Node, _Builder, text_of, walk
from app.library.config import get_library_dir
from app.library.models import Work

# Suba ao mudar a divisão ou as classes: os livros são preparados de novo.
VERSION = 2
# Tamanhos em bytes. Capítulos curtos vão juntos; capítulo longo é cortado entre dois blocos.
MIN_PART, HEADING_PART, MAX_PART = 40_000, 90_000, 140_000
MAX_DEPTH = 40
RUN_CHARS = 1200
# Títulos com menos letras do que isto entre eles formam um só nome, como no coletor (`_mark_chapters`).
TITLE_GAP = 40
# Menos letras do que isto antes da primeira marca é folha de rosto, e não um capítulo. É também a menor média, como no coletor.
OPENING_LETTERS = 1200
# Um capítulo maior do que esta parte do livro é dividido nos títulos que tem dentro.
LARGEST_CHAPTER = 0.3
MAX_NAME = 200
IMAGE_NAME = re.compile(r"img\d{4,6}\.(?:png|jpg|gif|webp)")
IMAGE_TYPES = {ext: f"image/{'jpeg' if ext == 'jpg' else ext}" for ext in IMAGES.values()}
_SAFE = re.compile(r"[a-z0-9][a-z0-9_-]{0,119}", re.I)
# Só o que tem sentido para o texto. Nada de estilo, evento, formulário ou endereço.
_ATTRIBUTES = {"lang", "dir", "title", "colspan", "rowspan", "scope", "start", "value", "type", "alt"}
_MATH_ATTRIBUTES = {"mathvariant", "display", "stretchy", "columnalign", "rowspan", "colspan", "dir"}
# Blocos em que se pode cortar por dentro, reabrindo-os na parte seguinte.
_OPEN = {"div", "section", "article", "main", "blockquote", "center", "header", "footer", "nav", "aside", "address", "ul", "ol", "dl"}
_TABLE = {"table", "tbody", "thead", "tfoot"}
_UNIT = {"tr", "li", "figure", "pre", "dd", "dt", "caption", "figcaption"}
_BLOCKS = BLOCKS | {"caption", "figcaption", "dl", "tbody", "thead", "tfoot", "th", "hr"}
_PLAIN = {"font": "span", "center": "div", "main": "div", "tt": "code", "acronym": "abbr", "strike": "s", "big": "span", "small": "span"}
_NOT_LETTER = re.compile(r"[\W_]+")
logger = logging.getLogger(__name__)
_lock = Lock()  # um livro por vez: a máquina tem pouca memória


class ReadingError(RuntimeError):
    pass


@dataclass
class ReadingBook:
    parts: list[str] = field(default_factory=list)
    # Primeiro trecho de cada parte e quantas letras vêm antes dela.
    starts: list[tuple[int, int]] = field(default_factory=list)
    units: int = 0
    letters: int = 0
    toc: list[dict] = field(default_factory=list)
    chapters: list[dict] = field(default_factory=list)


def count_letters(text: str) -> int:
    return len(_NOT_LETTER.sub("", text))


# ------------------------------------------------------------------------------------------------ árvore

def parse(body: str) -> Node:
    """A mesma leitura do coletor: só entram as marcas permitidas, e o conteúdo ativo some."""
    builder = _Builder()
    builder.feed(body)
    builder.close()
    return builder.root


def _has_block(node: Node) -> bool:
    return any(n.tag in _BLOCKS for n in walk(node) if n is not node)


def _has_content(item: Node | str) -> bool:
    if isinstance(item, str):
        return bool(item.strip())
    return any(n.tag in ("img", "hr") for n in walk(item)) or bool(text_of(item).strip())


def _safe_attributes(root: Node, work_id: int, key: str, sizes: dict[str, tuple[int, int]]) -> None:
    """A lista de permissão é aplicada de novo aqui, porque o pacote ficou guardado em disco (FR-010)."""
    seen: set[str] = set()
    for node in walk(root):
        old, new = node.attrs, {}
        allowed = _MATH_ATTRIBUTES if node.tag in MATH else _ATTRIBUTES
        for name, value in old.items():
            if name in allowed and value:
                new[name] = value[:500]
        if new.get("dir", "ltr").lower() not in ("ltr", "rtl", "auto"):
            del new["dir"]
        for name in ("id", "name"):
            anchor = _anchor(old.get(name, ""))
            if anchor and anchor not in seen:
                seen.add(anchor)
                new["id"] = anchor
                break
        if old.get("class"):
            new["class"] = " ".join(c for c in old["class"].split() if re.fullmatch(r"lt-[a-z]+\d?", c))
        if node.tag == "a" and old.get("href", "").startswith("#"):
            new["href"] = "#" + _anchor(old["href"][1:])
        if node.tag == "img":
            name = old.get("src", "").removeprefix("imagens/")
            if IMAGE_NAME.fullmatch(name) and name in sizes:
                width, height = _shown_size(old, sizes[name])
                new |= {"src": f"/api/biblioteca/obras/{work_id}/texto/imagens/{name}?v={key[:8]}", "width": str(width),
                        "height": str(height), "loading": "lazy", "decoding": "async"}
            new.setdefault("alt", "")
        node.attrs = new


def _anchor(name: str) -> str:
    """Prefixo próprio, para o livro nunca ocupar um ``id`` do site."""
    return "t-" + re.sub(r"\s+", "_", name.strip())[:200] if name.strip() else ""


def _shown_size(attrs: dict[str, str], natural: tuple[int, int]) -> tuple[int, int]:
    width, height = natural
    wanted = re.fullmatch(r"(\d{1,4})(?:px)?", attrs.get("width", "").strip())
    if wanted and 0 < int(wanted[1]) < width:
        return int(wanted[1]), max(1, round(height * int(wanted[1]) / width))
    return width, height


def _normalize(root: Node) -> None:
    """Deixa cada nível só com blocos ou só com texto, para poder numerar e cortar."""
    for node in walk(root):
        # <p> nunca fechado e ligação em volta de blocos: o navegador remontaria isso de outro jeito.
        if node.tag not in _OPEN | _TABLE | _UNIT and node.tag not in MATH and node.tag not in ("td", "th") and _has_block(node):
            names = {"b": "lt-b", "strong": "lt-b", "i": "lt-i", "em": "lt-i"}.get(node.tag)
            if node.tag in HEADINGS:
                continue
            if names:
                node.attrs["class"] = f"{node.attrs.get('class', '')} {names}".strip()
            node.attrs.pop("href", None)
            node.tag = "div"
        elif node.tag in _PLAIN:
            if node.tag in ("big", "small"):
                node.attrs["class"] = f"{node.attrs.get('class', '')} {'lt-gr' if node.tag == 'big' else 'lt-pq'}".strip()
            node.tag = _PLAIN[node.tag]
    stack = [(root, 0)]
    while stack:
        node, depth = stack.pop()
        if node is not root and not _opens(node, depth):
            continue
        node.children = _wrap_runs(node.children, node.tag not in ("ul", "ol", "dl"))
        stack.extend((c, depth + 1) for c in node.children if isinstance(c, Node))


def _opens(node: Node, depth: int) -> bool:
    """O bloco é só um invólucro: dá para olhar dentro dele."""
    return node.tag in _OPEN and depth < MAX_DEPTH and _has_block(node)


def _wrap_runs(children: list[Node | str], wrap: bool) -> list[Node | str]:
    """Texto solto entre blocos vira um bloco próprio, partido nas linhas em branco."""
    output: list[Node | str] = []
    run: list[Node | str] = []
    size = 0

    def close() -> None:
        nonlocal run, size
        if wrap and any(_has_content(c) for c in run):
            block = Node("div")
            block.children = run
            output.append(block)
        else:
            output.extend(run)
        run, size = [], 0

    for child in children:
        if isinstance(child, Node) and (child.tag in _BLOCKS or _has_block(child)):
            close()
            output.append(child)
            continue
        run.append(child)
        size += len(child) if isinstance(child, str) else len(text_of(child))
        if isinstance(child, Node) and child.tag == "br" and size:
            solid = [c for c in run[:-1] if isinstance(c, Node) or c.strip()]
            if size > RUN_CHARS or solid and isinstance(solid[-1], Node) and solid[-1].tag == "br":
                close()
    close()
    return output


# ------------------------------------------------------------------------------------------------ divisão

def _chapter_starts(root: Node, chapters: set[str]) -> tuple[set[int], set[int]]:
    """Onde começa cada capítulo e cada título: antes do bloco que os envolve e das âncoras vazias que vêm antes."""
    parents: dict[int, Node] = {}
    for node in walk(root):
        for child in node.children:
            if isinstance(child, Node):
                parents[id(child)] = node
    first, second = set(), set()
    for node in walk(root):
        if node.tag not in HEADINGS:
            continue
        start = node
        while (parent := parents.get(id(start))) is not None:
            index = next(i for i, c in enumerate(parent.children) if c is start)
            while index and not _has_content(parent.children[index - 1]):
                index -= 1
                if isinstance(parent.children[index], Node):
                    start = parent.children[index]
            if index or parent is root or parent.tag not in _OPEN:
                break
            start = parent
        (first if node.attrs.get("id") in chapters else second).add(id(start))
    return first, second


class _Writer:
    def __init__(self, book: ReadingBook, first: set[int], second: set[int]) -> None:
        self.book, self.first, self.second = book, first, second
        self.output: list[str] = []
        self.size = 0
        self.open: list[Node] = []
        self.after_heading = False
        self.items: dict[int, int] = {}  # itens já escritos de cada lista numerada
        self.anchors: dict[str, tuple[int, int, int]] = {}  # âncora -> (parte, trecho, letras antes)
        self.start = (0, 0)

    def _put(self, text: str) -> None:
        self.output.append(text)
        self.size += len(text.encode())

    def _tag(self, node: Node, *, again: bool = False, unit: bool = False) -> str:
        anchor = node.attrs.get("id")
        if anchor and not again:
            self.anchors[anchor] = (len(self.book.parts), self.book.units, self.book.letters)
        values = node.attrs
        if again:
            values = {k: v for k, v in values.items() if k != "id"}
            if node.tag == "ol":  # a numeração continua na parte seguinte
                first = values.get("start", "1")
                values["start"] = str((int(first) if re.fullmatch(r"-?\d{1,6}", first) else 1) + self.items.get(id(node), 0))
        attrs = "".join(f' {k}="{escape(v)}"' for k, v in values.items())
        return f"<{node.tag}{attrs}{f' data-n="{self.book.units}"' if unit else ''}>"

    def cut(self) -> None:
        for node in reversed(self.open):
            self.output.append(f"</{node.tag}>")
        self.book.parts.append("".join(self.output))
        self.book.starts.append(self.start)
        self.start = (self.book.units, self.book.letters)
        self.output, self.size = [], 0
        for node in self.open:
            self._put(self._tag(node, again=True))

    def _maybe_cut(self, node: Node) -> None:
        if self.after_heading:
            return  # o título nunca fica sozinho no fim da parte
        limit = MIN_PART if id(node) in self.first else HEADING_PART if id(node) in self.second else MAX_PART
        if self.size >= limit:
            self.cut()

    def inline(self, item: Node | str) -> None:
        """Escreve um trecho inteiro. Sem recursão: marcas nunca fechadas viram milhares de níveis."""
        stack: list[Node | str | tuple[str]] = [item]
        while stack:
            current = stack.pop()
            if isinstance(current, tuple):
                self._put(current[0])
            elif isinstance(current, str):
                self._put(escape(current, quote=False))
            else:
                self._put(self._tag(current))
                if current.tag not in VOID:
                    stack.append((f"</{current.tag}>",))
                    stack.extend(reversed(current.children))

    def unit(self, node: Node) -> None:
        if not _has_content(node):
            self.inline(node)
            return
        self._put(self._tag(node, unit=True))
        if node.tag not in VOID:
            for child in node.children:
                self.inline(child)
            self._put(f"</{node.tag}>")
        self.book.units += 1
        self.book.letters += count_letters(text_of(node))
        self.after_heading = node.tag in HEADINGS

    def table(self, node: Node) -> None:
        """Tabela não é cortada, e cada linha é um trecho. O invólucro deixa a larga rolar sozinha."""
        self._put('<div class="lt-tab" tabindex="0" role="region" aria-label="Tabela">')
        stack: list[Node | str | tuple[str]] = [node]
        while stack:
            item = stack.pop()
            if isinstance(item, tuple):
                self._put(item[0])
            elif isinstance(item, str):
                self.inline(item)
            elif item.tag in _TABLE:
                self._put(self._tag(item))
                stack.append((f"</{item.tag}>",))
                stack.extend(reversed(item.children))
            elif item.tag in _UNIT:
                self.unit(item)
            else:
                self.inline(item)
        self._put("</div>")
        self.after_heading = False

    def container(self, node: Node, depth: int) -> None:
        for child in node.children:
            if isinstance(child, str):
                self.inline(child)
                continue
            self._maybe_cut(child)
            if child.tag == "table":
                self.table(child)
            elif _opens(child, depth):
                self._put(self._tag(child))
                self.open.append(child)
                self.container(child, depth + 1)
                self.open.pop()
                self._put(f"</{child.tag}>")
            elif child.tag in _BLOCKS and child.tag != "hr":
                self.unit(child)
                if node.tag == "ol" and child.tag == "li":
                    self.items[id(node)] = self.items.get(id(node), 0) + 1
            else:
                self.inline(child)


def build(body: str, css: str, headings: list, work_id: int, key: str, sizes: dict[str, tuple[int, int]]) -> ReadingBook:
    root = parse(body)
    chapters = {_anchor(n.attrs.get("id", "")) for n in walk(root) if "lt-capitulo" in n.attrs.get("class", "").split()}
    translate_styles(root, css)
    _safe_attributes(root, work_id, key, sizes)
    _normalize(root)
    book = ReadingBook()
    writer = _Writer(book, *_chapter_starts(root, chapters))
    writer.container(root, 1)
    writer.cut()
    top = min((level for _, level, _ in headings), default=1)
    for anchor, level, title in headings:
        if (place := writer.anchors.get(_anchor(anchor))) is not None:
            book.toc.append({"title": title, "depth": min(3, level - top), "anchor": _anchor(anchor), "part": place[0], "unit": place[1]})
    book.chapters = _chapters(headings, chapters, writer.anchors, book.letters)
    parts_of = {anchor: place[0] for anchor, place in writer.anchors.items()}
    book.parts = [_mark_links(part, number, parts_of) for number, part in enumerate(book.parts)]
    return book


@dataclass
class _Titles:
    """Títulos seguidos, sem texto entre eles: um só começo."""
    anchor: str
    level: int
    marked: bool
    part: int
    unit: int
    letters: int
    names: list[str]


def _title_groups(headings: list, marked: set[str], anchors: dict[str, tuple[int, int, int]]) -> list[_Titles]:
    groups: list[_Titles] = []
    end = 0
    for raw, level, title in headings:
        anchor, title = _anchor(raw), " ".join(title.split())
        if (place := anchors.get(anchor)) is None:
            continue
        part, unit, letters = place
        if groups and anchor not in marked and letters - end < TITLE_GAP:
            last = groups[-1]
            last.level = min(last.level, level)
            if title not in last.names:
                last.names.append(title)
        else:
            groups.append(_Titles(anchor, level, anchor in marked, part, unit, letters, [title]))
        end = letters + count_letters(title)
    return groups


def _chapters(headings: list, marked: set[str], anchors: dict[str, tuple[int, int, int]], total: int) -> list[dict]:
    """Capítulos do livro (spec 138): as marcas do coletor, a abertura e as divisões de um trecho grande demais.

    O coletor não marca a abertura quando nada vem antes dela, e às vezes marca só a folha de rosto e o livro inteiro.
    """
    groups = _title_groups(headings, marked, anchors)
    starts = [i for i, g in enumerate(groups) if g.marked]
    if not starts:
        return []
    if starts[0] and groups[0].letters < TITLE_GAP and groups[starts[0]].letters >= OPENING_LETTERS:
        starts.insert(0, 0)
    sections = {i: "" for i in starts}
    waiting = list(starts)
    while waiting:
        i = waiting.pop()
        after = next((s for s in sorted(sections) if s > i), len(groups))
        end = groups[after].letters if after < len(groups) else total
        if end - groups[i].letters <= total * LARGEST_CHAPTER:
            continue
        for level in range(1, 7):
            inside = [n for n in range(i + 1, after) if groups[n].level <= level]
            if len(inside) >= 2 and (end - groups[i].letters) / (len(inside) + 1) >= OPENING_LETTERS:
                sections |= {n: groups[i].names[0] for n in inside}
                waiting += inside
                break
    names: dict[int, str] = {}
    section = ""
    for i in sorted(sections):
        names[i] = " — ".join(groups[i].names)
        section = groups[i].names[0] if len(groups[i].names) > 1 else section
        sections[i] = sections[i] or section
    repeated = {name for name, count in Counter(names.values()).items() if count > 1}
    seen: Counter[str] = Counter()
    found = []
    for i, name in names.items():
        if name in repeated and sections[i] and sections[i] not in groups[i].names:
            name = f"{sections[i]} — {name}"
        name = name[:MAX_NAME].strip()
        seen[name] += 1
        if seen[name] > 1:
            name = f"{name} ({seen[name]})"
        found.append({"title": name, "anchor": groups[i].anchor, "part": groups[i].part, "unit": groups[i].unit})
    return found


def _mark_links(html: str, number: int, parts_of: dict[str, int]) -> str:
    """Diz em que parte está o destino de cada ligação; a que não leva a lugar nenhum perde o endereço."""
    def replace(found: re.Match) -> str:
        part = parts_of.get(unescape(found[2]))
        if part is None:
            return found[1] + found[3]
        return found[0] if part == number else f'{found[1]} href="#{found[2]}" data-parte="{part}"{found[3]}'

    # No texto e nos atributos, "<" e ">" saem sempre escapados: isto só casa com as marcas escritas aqui.
    return re.sub(r'(<a\b[^<>]*?) href="#([^"<>]*)"([^<>]*>)', replace, html)


# ------------------------------------------------------------------------------------------------ pacote e guarda

def package_path(work: Work) -> Path | None:
    """O HTML que deu origem ao PDF. PDF enviado à mão não tem texto, mesmo num livro que veio do coletor."""
    if not work.source_id or not (_SAFE.fullmatch(work.source) and _SAFE.fullmatch(work.source_id)):
        return None
    if not any(f.is_generated for f in work.files):
        return None
    path = get_library_dir() / "html" / f"{work.source}-{work.source_id}.zip"
    return path if path.is_file() else None


def package_key(path: Path) -> str:
    stat = path.stat()
    return hashlib.sha256(f"{VERSION}:{path.name}:{stat.st_size}:{stat.st_mtime_ns}".encode()).hexdigest()[:16]


def reading_dir() -> Path:
    return get_library_dir() / "leitura"


def reading_bytes() -> int:
    try:
        with os.scandir(reading_dir()) as entries:
            return sum(e.stat().st_size for e in entries if e.is_file())
    except FileNotFoundError:
        return 0


def _image_sizes(archive: zipfile.ZipFile) -> dict[str, tuple[int, int]]:
    from PIL import Image

    sizes = {}
    for info in archive.infolist():
        name = info.filename.removeprefix("imagens/")
        if info.filename.startswith("imagens/") and IMAGE_NAME.fullmatch(name):
            try:
                with archive.open(info) as handle, Image.open(io.BytesIO(handle.read())) as image:
                    sizes[name] = image.size
            except Exception:  # noqa: BLE001 — imagem ruim: o texto segue com a descrição dela
                logger.warning("Imagem ilegível no texto guardado: %s", name)
    return sizes


def _prepare(work_id: int, package: Path, key: str, target: Path) -> None:
    with zipfile.ZipFile(package) as archive:
        data = json.loads(archive.read("limpo.json"))
        sizes = _image_sizes(archive)
    book = build(data["body"], data.get("css", ""), data.get("headings", []), work_id, key, sizes)
    index = {"parts": [{"unit": u, "letters": n} for u, n in book.starts], "units": book.units, "letters": book.letters, "toc": book.toc,
             "chapters": book.chapters}
    partial = target.with_suffix(".parte")
    try:
        with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("indice.json", json.dumps(index, ensure_ascii=False))
            for number, html in enumerate(book.parts):
                archive.writestr(f"{number}.html", html)
        os.replace(partial, target)
    finally:
        partial.unlink(missing_ok=True)


def prepared_file(work: Work) -> Path | None:
    """O texto pronto do livro, preparado se faltar. ``None``: este livro não tem texto."""
    package = package_path(work)
    if package is None:
        return None
    key, folder = package_key(package), reading_dir()
    target = folder / f"{work.id}-{key}.zip"
    if target.is_file():
        return target
    with _lock:
        if not target.is_file():
            folder.mkdir(parents=True, exist_ok=True)
            try:
                _prepare(work.id, package, key, target)
            except Exception as error:
                raise ReadingError(f"Falha ao preparar o texto da obra {work.id}.") from error
            for old in folder.glob(f"{work.id}-*.zip"):
                if old != target:
                    try:
                        old.unlink()
                    except OSError:
                        logger.info("Texto antigo ainda em uso: %s", old.name)
    return target


def read_index(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        return json.loads(archive.read("indice.json"))


def read_part(path: Path, number: int) -> str | None:
    with zipfile.ZipFile(path) as archive:
        try:
            return archive.read(f"{number}.html").decode()
        except KeyError:
            return None


def read_image(work: Work, name: str) -> tuple[bytes, str] | None:
    package = package_path(work)
    if package is None or not IMAGE_NAME.fullmatch(name):
        return None
    with zipfile.ZipFile(package) as archive:
        try:
            return archive.read(f"imagens/{name}"), IMAGE_TYPES[name.rsplit(".", 1)[1]]
        except KeyError:
            return None
