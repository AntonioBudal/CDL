"""Do pacote da fonte ao livro limpo (FR-007): extração segura, sem marca, sem conteúdo ativo e sem endereço externo.

Só saem o cabeçalho, o rodapé, a licença e os créditos da transcrição que citam a marca. Na dúvida nada é apagado: o
livro recebe um alerta e vai para conferência.
"""
from __future__ import annotations

import io
import json
import re
import zipfile
from collections.abc import Iterator, Mapping
from dataclasses import asdict, dataclass, field
from html import escape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath

MB = 1024 * 1024
MAX_HTML = 25 * MB
MAX_TOTAL = 400 * MB
MAX_ENTRIES = 5000
MAX_RATIO = 200
MAX_IMAGE_SIDE = 1600
MIN_TEXT = 1500
SCAN = 6000

VOID = {"br", "hr", "img", "col", "wbr"}
DROP = {"script", "style", "iframe", "object", "embed", "noscript", "template", "svg", "canvas", "audio", "video", "applet",
        "select", "textarea", "button", "title", "annotation", "annotation-xml", "frameset", "map"}
DROP_VOID = {"input", "link", "meta", "base", "source", "track", "param", "area", "frame", "keygen", "bgsound"}
MATH = {"math", "mi", "mo", "mn", "ms", "mrow", "msup", "msub", "msubsup", "mfrac", "msqrt", "mroot", "mtext", "mtable", "mtr",
        "mtd", "mover", "munder", "munderover", "mstyle", "mspace", "mpadded", "mphantom", "mfenced", "menclose",
        "mmultiscripts", "mprescripts", "none", "semantics"}
ALLOWED = MATH | {
    "a", "abbr", "acronym", "address", "article", "aside", "b", "bdi", "bdo", "big", "blockquote", "br", "caption", "center",
    "cite", "code", "col", "colgroup", "dd", "del", "dfn", "div", "dl", "dt", "em", "figcaption", "figure", "font", "footer",
    "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "i", "img", "ins", "kbd", "li", "main", "nav", "ol", "p", "pre", "q",
    "rp", "rt", "ruby", "s", "samp", "section", "small", "span", "strike", "strong", "sub", "sup", "table", "tbody", "td",
    "tfoot", "th", "thead", "tr", "tt", "u", "ul", "var", "wbr"}
ATTRIBUTES = {"id", "class", "style", "title", "lang", "dir", "colspan", "rowspan", "align", "valign", "width", "height", "start",
              "type", "value", "name", "alt", "border", "cellpadding", "cellspacing", "color", "size", "face", "mathvariant",
              "display", "stretchy", "columnalign", "clear", "noshade", "span", "scope", "headers"}
BLOCKS = {"p", "div", "li", "pre", "blockquote", "section", "td", "h1", "h2", "h3", "h4", "h5", "h6", "address", "dd", "dt",
          "table", "ul", "ol", "aside", "figure", "center", "article", "header", "footer", "nav", "main", "tr"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
IMAGES = {"PNG": "png", "JPEG": "jpg", "GIF": "gif", "WEBP": "webp"}

BRAND = re.compile(r"project\s+gutenberg|gutenberg(?:-tm|™|\.org|\.net)|\bpglaf\b|gutenberg\s+(?:e-?text|e-?book|literary)", re.I)
VOLUNTEERS = re.compile(r"distributed\s+proofread|pgdp\.net|\bpgdp\b", re.I)
CREDIT = re.compile(
    r"\b(?:produced|prepared|transcribed|scanned|digiti[sz]ed|proofread|created|made\s+available|e-?text|ebook|"
    r"transcriber|this\s+file|this\s+book\s+was|online\s+distributed|produit|produzido|producido|prodotto|erstellt|"
    r"geproduceerd|tuotti|tuottanut)\b", re.I)
CREDIT_START = re.compile(r"\s*(?:e-?text\s+)?(?:produced|prepared|transcribed|scanned)\s+by\b", re.I)
START = re.compile(r"\*\*\*\s*START OF (?:TH(?:E|IS) )?PROJECT GUTENBERG[^*]*\*\*\*", re.I)
END = re.compile(r"\*\*\*\s*END OF (?:TH(?:E|IS) )?PROJECT GUTENBERG[^*]*\*\*\*", re.I)

# O que a folha de rosto diz e a ficha não: uma pessoa a mais pode mudar os direitos.
CREDITED = {
    "tradutor": re.compile(
        r"\btranslated\s+(?:[\w'’.,-]+\s+){0,6}by\b|\btranslation\s+by\b|\btraduit\s+(?:[\w'’.,-]+\s+){0,5}par\b|\btraduction\s+(?:nouvelle\s+)?(?:de|par)\b|"
        r"\btraduzid[oa]s?\s+(?:[\w'’.,-]+\s+){0,4}por\b|\btradu[cç][cç]?[aã]o\s+(?:portugue[sz]a\s+)?(?:de|por)\b|\btraducid[oa]\s+(?:[\w'’.,-]+\s+){0,4}por\b|"
        r"\btraducci[oó]n\s+(?:[\w'’.,-]+\s+){0,3}(?:de|por)\b|\btraduzione\s+(?:[\w'’.,-]+\s+){0,2}di\b|\btradott[oa]\s+(?:[\w'’.,-]+\s+){0,4}da\b|"
        r"\b(?:über|ueber)setz(?:t|ung)\s+(?:[\w'’.,-]+\s+){0,5}von\b|\bvertaald\s+(?:[\w'’.,-]+\s+){0,4}door\b|\bsuomentanut\b|\bsuomensi\b|\bford[ií]totta\b", re.I),
    "ilustrador": re.compile(
        r"\billustrat(?:ed|ions?)\s+(?:[\w'’.,-]+\s+){0,6}by\b|\bdrawings\s+by\b|\billustr(?:é|ations?)\s+(?:[\w'’.,-]+\s+){0,3}(?:par|de)\b|\bdessins\s+(?:de|par)\b|"
        r"\bilustra(?:do|da|[cç][oõ]es|ciones)\s+(?:[\w'’.,-]+\s+){0,3}(?:por|de)\b|\billustrazioni\s+di\b|\bmit\s+(?:[\w'’.,-]+\s+){0,5}von\s+[A-Z]", re.I),
    "prefaciador": re.compile(
        r"\b(?:introduction|introductory\s+note|preface|foreword)\s+by\b|\bpr[ée]face\s+(?:de|par)\b|\bpref[aá]cio\s+(?:de|por)\b|"
        r"\bpr[oó]logo\s+(?:de|por)\b|\bprefazione\s+di\b|\b(?:einleitung|vorwort)\s+von\b", re.I),
    "organizador": re.compile(r"\bedited\s+(?:[\w'’.,-]+\s+){0,6}by\b|\bherausgegeben\s+von\b|\ba\s+cura\s+di\b", re.I),
}
LABEL = {"tradutor": "tradução", "ilustrador": "ilustrações", "prefaciador": "prefácio ou introdução", "organizador": "organização"}


class CleanError(ValueError):
    """O pacote não serve: perigoso, sem livro ou grande demais."""


# ------------------------------------------------------------------------------------------------ pacote

def _safe_name(name: str) -> str | None:
    path = PurePosixPath(name.replace("\\", "/"))
    if path.is_absolute() or ".." in path.parts or ":" in name or not path.name or "\x00" in name:
        return None
    return str(path)


def open_package(path: Path) -> tuple[zipfile.ZipFile, dict[str, zipfile.ZipInfo]]:
    """Confere o pacote inteiro antes de ler qualquer coisa. Nada é extraído pelo nome que veio nele."""
    try:
        archive = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as error:
        raise CleanError("O pacote está corrompido.") from error
    entries: dict[str, zipfile.ZipInfo] = {}
    total = 0
    try:
        infos = archive.infolist()
        if len(infos) > MAX_ENTRIES:
            raise CleanError("O pacote tem arquivos demais.")
        for info in infos:
            if info.is_dir():
                continue
            name = _safe_name(info.filename)
            if name is None or (info.external_attr >> 16) & 0o170000 == 0o120000 or info.flag_bits & 1:
                raise CleanError("O pacote tem um arquivo com caminho perigoso ou protegido.")
            total += info.file_size
            if total > MAX_TOTAL or (info.file_size > 10 * MB and info.file_size > MAX_RATIO * max(1, info.compress_size)):
                raise CleanError("O pacote se expande demais.")
            entries[name] = info
    except CleanError:
        archive.close()
        raise
    return archive, entries


def _read(archive: zipfile.ZipFile, info: zipfile.ZipInfo, limit: int) -> bytes:
    try:
        with archive.open(info) as handle:
            data = handle.read(limit + 1)  # o tamanho declarado pode mentir
    except (zipfile.BadZipFile, OSError, RuntimeError, EOFError, ValueError) as error:
        raise CleanError("O pacote está corrompido.") from error
    if len(data) > limit:
        raise CleanError("Um arquivo do pacote é grande demais.")
    return data


# ------------------------------------------------------------------------------------------------ árvore

class Node:
    __slots__ = ("tag", "attrs", "children")

    def __init__(self, tag: str, attrs: dict[str, str] | None = None) -> None:
        self.tag, self.attrs = tag, attrs or {}
        self.children: list[Node | str] = []


def walk(node: Node) -> Iterator[Node]:
    stack = [node]
    while stack:
        current = stack.pop()
        yield current
        stack.extend(c for c in reversed(current.children) if isinstance(c, Node))


def text_of(node: Node) -> str:
    parts: list[str] = []
    stack: list[Node | str] = [node]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            parts.append(item)
            continue
        if item.tag in BLOCKS or item.tag == "br":
            parts.append("\n")
        stack.extend(reversed(item.children))
    return "".join(parts)


def _length(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


class _Builder(HTMLParser):
    """Monta a árvore só com o permitido. O texto de elementos desconhecidos fica; o de elementos ativos, não."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("main")
        self._stack = [self.root]
        self._skip: str | None = None
        self._depth = 0
        self._boilerplate = False
        self.css: list[str] = []
        self.boilerplate_blocks = 0
        self.removed = 0
        self._in_style = False

    def handle_starttag(self, tag: str, attrs) -> None:
        if self._skip is not None:
            if tag == self._skip:
                self._depth += 1
            return
        values = {k.lower(): v or "" for k, v in attrs}
        classes = values.get("class", "").split()
        if values.get("id") in ("pg-header", "pg-footer") or "pg-boilerplate" in classes:
            self.boilerplate_blocks += 1
            self._skip, self._depth, self._boilerplate = tag, 1, True
            return
        if tag in DROP:
            self._skip, self._depth, self._boilerplate = tag, 1, False
            self._in_style = tag == "style"
            return
        if tag not in ALLOWED or tag in DROP_VOID:
            return
        node = Node(tag, {k: v for k, v in values.items() if k in ATTRIBUTES or k in ("href", "src")})
        self._stack[-1].children.append(node)
        if tag not in VOID:
            self._stack.append(node)

    def handle_startendtag(self, tag: str, attrs) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if self._skip is not None:
            if tag == self._skip:
                self._depth -= 1
                if self._depth == 0:
                    self._skip, self._in_style = None, False
            return
        for i in range(len(self._stack) - 1, 0, -1):
            if self._stack[i].tag == tag:
                del self._stack[i:]
                return

    def handle_data(self, data: str) -> None:
        if self._in_style:
            self.css.append(data)
        elif self._skip is None:
            self._stack[-1].children.append(data)
        elif self._boilerplate:
            self.removed += _length(data)


# ------------------------------------------------------------------------------------------------ estilo

def _unescape_css(css: str) -> str:
    def char(match: re.Match) -> str:
        code = int(match[1], 16)
        return chr(code) if 0 < code < 0x110000 and not 0xD800 <= code < 0xE000 else ""

    return re.sub(r"\\([0-9a-fA-F]{1,6})\s?", char, css)


_ACTIVE_CSS = re.compile(r"url\s*\(|image-set\s*\(|\bsrc\s*\(|expression\s*\(|behaviou?r\s*:|-moz-binding|@import|javascript:", re.I)


def clean_css(css: str) -> str:
    """Mantém o estilo do livro; tira o que carrega algo de fora e o que brigaria com a página impressa."""
    css = re.sub(r"/\*.*?\*/|<!--|-->", " ", css, flags=re.S).replace("<", "")
    css = re.sub(r"@import[^;]*;?|@charset[^;]*;?|@namespace[^;]*;?", " ", css, flags=re.I)
    css = re.sub(r"@(?:font-face|page)\b[^{]*\{[^{}]*\}", " ", css, flags=re.I)
    css = re.sub(r"[^{};]*:[^{};]*\burl\s*\((?:\"[^\"]*\"|'[^']*'|[^)]*)\)[^{};]*;?", " ", css, flags=re.I)
    css = re.sub(r"position\s*:\s*fixed", "position: static", css, flags=re.I)
    css = re.sub(r"[^{}]*#pg-[^{}]*\{[^{}]*\}", " ", css)
    # Disfarce com escapes (\75rl) ou sobra inesperada: melhor perder o estilo que arriscar.
    return "" if _ACTIVE_CSS.search(_unescape_css(css)) else css.strip()


# ------------------------------------------------------------------------------------------------ limpeza

@dataclass
class CleanBook:
    body: str
    css: str
    images: list[str] = field(default_factory=list)
    alerts: list[str] = field(default_factory=list)
    # (âncora, nível, texto) dos títulos, para o sumário.
    headings: list[tuple[str, int, str]] = field(default_factory=list)
    has_own_index: bool = False
    chars: int = 0
    removed_chars: int = 0
    # Caminhos, dentro do pacote, das imagens que o livro usa e que não vieram.
    missing: list[str] = field(default_factory=list)

    def save(self, folder: Path) -> None:
        (folder / "limpo.json").write_text(json.dumps(asdict(self), ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, folder: Path) -> CleanBook:
        data = json.loads((folder / "limpo.json").read_text(encoding="utf-8"))
        return cls(**{**data, "headings": [tuple(h) for h in data["headings"]]})


def _cut_by_markers(html: str) -> tuple[str, bool]:
    """Pacotes antigos sem os blocos marcados: usa as linhas "*** START/END OF"."""
    start, end = START.search(html), None
    for end in END.finditer(html):
        pass
    if start is None or end is None or end.start() < start.end():
        return html, False
    return html[start.end():end.start()], True


def _drop_credits(root: Node) -> int:
    """Tira os créditos da transcrição que citam a marca: blocos curtos, sem outro bloco dentro."""
    removed = 0
    for parent in list(walk(root)):
        kept = []
        for child in parent.children:
            if isinstance(child, Node) and child.tag in BLOCKS and not any(n.tag in BLOCKS for n in walk(child) if n is not child):
                text = text_of(child)
                if len(text) < 1200 and (BRAND.search(text) or VOLUNTEERS.search(text)) and CREDIT.search(text):
                    removed += _length(text)
                    # O crédito partido em dois parágrafos: "Produced by Fulana and the Online Distributed" / "Proofreading Team…".
                    before = next((k for k in reversed(kept) if isinstance(k, Node) or k.strip()), None)
                    if isinstance(before, Node) and len(text_of(before)) < 300 and CREDIT_START.match(text_of(before)):
                        removed += _length(text_of(before))
                        kept.remove(before)
                    continue
            kept.append(child)
        parent.children = kept
    return removed


def _save_image(data: bytes, folder: Path, number: int) -> str | None:
    from PIL import Image

    try:
        with Image.open(io.BytesIO(data)) as probe:
            kind = IMAGES.get(probe.format or "")
            if kind is None or probe.width * probe.height > 80_000_000:
                return None
            probe.verify()
        name = f"img{number:04d}.{kind}"
        with Image.open(io.BytesIO(data)) as image:
            if max(image.size) > MAX_IMAGE_SIDE and not getattr(image, "is_animated", False):
                original = image.format
                if image.mode == "P":
                    image = image.convert("RGBA" if "transparency" in image.info else "RGB")
                elif image.mode == "1":
                    image = image.convert("L")
                image.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE), Image.Resampling.LANCZOS)
                output = io.BytesIO()
                image.save(output, original, **({"quality": 85, "optimize": True} if original == "JPEG" else {}))
                if output.tell() < len(data):
                    data = output.getvalue()
        (folder / name).write_bytes(data)
        return name
    except Exception:  # noqa: BLE001 — imagem corrompida falha de muitas formas dentro do Pillow
        return None


def _mark_chapters(root: Node) -> list[tuple[str, int, str]]:
    """Marca onde começa página nova e devolve os títulos. Títulos seguidos ("CAPÍTULO I" / "O começo") contam como um."""
    groups: list[list] = []  # [primeiro nó, nível, caracteres até o próximo grupo]
    headings: list[tuple[str, int, str]] = []
    since = 0
    stack: list[Node | str] = [root]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            since += _length(item)
            continue
        if item.tag in HEADINGS:
            label = " ".join(text_of(item).split())
            if label:
                level = int(item.tag[1])
                anchor = item.attrs.get("id") or f"lt-t{len(headings) + 1}"
                item.attrs["id"] = anchor
                if groups and since < 40:
                    groups[-1][1] = min(groups[-1][1], level)
                else:
                    if groups:
                        groups[-1][2] = since
                    groups.append([item, level, 0])
                headings.append((anchor, level, label[:200]))
                since = 0
            continue
        stack.extend(reversed(item.children))
    if groups:
        groups[-1][2] = since
    for limit in range(1, 7):
        chapters = [g for g in groups if g[1] <= limit]
        if len(chapters) >= 3:
            # Coletânea de textos curtos: uma página para cada desperdiçaria papel e tela.
            if sum(g[2] for g in groups) / len(chapters) >= 1200:
                first = next((n for n in walk(root) if n.tag == "img" or any(isinstance(c, str) and c.strip() for c in n.children)
                              or n.tag in HEADINGS), None)
                for node, _, _ in chapters:
                    if node is first:
                        continue  # nada antes dele: a página nova só deixaria uma folha em branco
                    node.attrs["class"] = f"{node.attrs.get('class', '')} lt-capitulo".strip()
            break
    return headings


def _serialize(root: Node) -> str:
    output: list[str] = []
    stack: list[Node | str | tuple[str]] = list(reversed(root.children))
    while stack:
        item = stack.pop()
        if isinstance(item, tuple):
            output.append(item[0])
        elif isinstance(item, str):
            output.append(escape(item, quote=False))
        else:
            output.append(f"<{item.tag}" + "".join(f' {k}="{escape(v)}"' for k, v in item.attrs.items()) + ">")
            if item.tag not in VOID:
                stack.append((f"</{item.tag}>",))
                stack.extend(reversed(item.children))
    return "".join(output)


def missing_credits(text: str, roles: set[str]) -> list[str]:
    start = " ".join(text[:SCAN].split())
    return [f"O início do livro cita {LABEL[role]}, mas a ficha da fonte não diz de quem."
            for role, pattern in CREDITED.items() if role not in roles and pattern.search(start)]


def clean_package(package: Path, folder: Path, roles: set[str], extras: Mapping[str, Path] | None = None) -> CleanBook:
    """Lê o pacote e grava ``limpo.json`` e ``imagens/`` em ``folder``. ``extras``: imagens buscadas fora do pacote."""
    archive, entries = open_package(package)
    with archive:
        pages = sorted((n for n in entries if n.lower().endswith((".html", ".htm", ".xhtml"))),
                       key=lambda n: -entries[n].file_size)
        if not pages:
            raise CleanError("O pacote não tem o livro em HTML.")
        page = pages[0]
        if entries[page].file_size > MAX_HTML:
            raise CleanError("Livro grande demais.")
        html = _read(archive, entries[page], MAX_HTML).decode("utf-8", errors="replace")
        alerts = ["O livro está dividido em vários arquivos; confira se veio inteiro."] if len(pages) > 1 else []
        if html.count("\ufffd") > 5:
            alerts.append("Há caracteres que não puderam ser lidos.")
        builder = _Builder()
        builder.feed(html)
        builder.close()
        marked = builder.boilerplate_blocks >= 2
        if not marked:
            cut, marked = _cut_by_markers(html)
            if marked:
                styles = builder.css
                builder = _Builder()
                builder.feed(cut)
                builder.close()
                builder.css = styles
        if not marked:
            alerts.append("Não encontrei o cabeçalho e o rodapé da fonte.")
        root = builder.root
        total = _length(text_of(root))
        credits = _drop_credits(root)
        images, missing = _resolve_links(root, archive, entries, PurePosixPath(page).parent, folder, extras or {})
    if missing:
        alerts.append("Falta 1 imagem do livro." if len(missing) == 1 else f"Faltam {len(missing)} imagens do livro.")
    headings = _mark_chapters(root)
    text = text_of(root)
    chars = _length(text)
    leftovers = BRAND.findall(text) + [v for n in walk(root) for v in n.attrs.values() if BRAND.search(v)]
    if leftovers:
        alerts.append(f"Ainda há {len(leftovers)} referência(s) ao Project Gutenberg no texto.")
    if chars < MIN_TEXT:
        alerts.append("O texto é curto demais para um livro.")
    if chars + credits < total * 0.98 or credits > max(3000, total * 0.05):
        alerts.append("A limpeza tirou texto demais.")
    alerts += missing_credits(text, roles)
    internal = sum(1 for n in walk(root) if n.tag == "a" and "href" in n.attrs)
    book = CleanBook(_serialize(root), clean_css("\n".join(builder.css)), images, alerts, headings,
                     has_own_index=internal >= 5, chars=chars, removed_chars=builder.removed + credits, missing=missing)
    book.save(folder)
    return book


def _resolve_links(root: Node, archive, entries, base: PurePosixPath, folder: Path, extras) -> tuple[list[str], list[str]]:
    """Imagens só do livro, regravadas com nome nosso; ligações só para dentro do livro."""
    target = folder / "imagens"
    target.mkdir(parents=True, exist_ok=True)
    for old in target.iterdir():
        old.unlink()
    saved: dict[str, str | None] = {}
    missing: list[str] = []
    ids = {n.attrs[k] for n in walk(root) for k in ("id", "name") if n.attrs.get(k)}
    for node in walk(root):
        if "style" in node.attrs:
            node.attrs["style"] = clean_css(node.attrs["style"])
            if not node.attrs["style"]:
                del node.attrs["style"]
        href = node.attrs.pop("href", None)
        if node.tag == "a" and href and href.startswith("#") and href[1:] in ids:
            node.attrs["href"] = href
        source = node.attrs.pop("src", None)
        if node.tag != "img":
            continue
        name = _safe_name(str(base / source)) if source and not re.match(r"[a-z][a-z0-9+.-]*:|//|/", source, re.I) else None
        if name not in saved:
            info = entries.get(name) if name else None
            data = _read(archive, info, 60 * MB) if info else extras[name].read_bytes() if name in extras else b""
            saved[name] = _save_image(data, target, len(saved) + 1) if data else None
            if saved[name] is None:
                missing.append(name or "")
        if saved[name]:
            node.attrs["src"] = f"imagens/{saved[name]}"
    return [n for n in saved.values() if n], missing
