"""Do livro limpo ao PDF (FR-008), com o Edge já instalado: sem janela, sem rede, sem scripts e com tempo máximo.

O perfil é temporário e só o processo aberto aqui é encerrado: o navegador que a pessoa estiver usando não é tocado.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from html import escape, unescape
from io import BytesIO
from pathlib import Path

from PIL import Image

from app.library.collector import resources
from app.library.collector.clean import CleanBook
from app.library.covers.draw import CoverData, draw_cover
from app.library.pdf_check import InvalidPdf, PdfInfo, check_pdf

TIMEOUT, MAX_TIMEOUT = 180, 1800
TIGHT_SECONDS = 5  # um aperto passageiro de memória não derruba a conversão
BIG_BOOK_MB = 1200  # abaixo disso quem aperta a memória é outro programa, e parar o livro não adianta
CHARS_PER_PAGE = 4500
MAX_INDEX = 400
COVER_WIDTH, COVER_PAPER = 1200, (239, 236, 230)
LABEL_POINTS = 15  # "Sobre este arquivo", na última página
CSP = "default-src 'none'; img-src file:; style-src 'unsafe-inline'; font-src 'none'; script-src 'none'"

# As margens laterais são do texto, não da folha: o Edge corta o que cai na margem da folha, e o recuo negativo de muitos
# livros punha ali a primeira letra de cada fala. O tipo de letra é do Windows; grego, cirílico e chinês caem nas fontes de reserva do sistema.
STYLE = """
@page{size:A5;margin:16mm 0 18mm;@bottom-center{content:counter(page);font:9pt Georgia,serif;color:#555}}
@page lt-capa{margin:0;@bottom-center{content:none}}
html{font-size:11pt}
body{margin:0!important;padding:0!important;max-width:none!important;width:auto!important;background:#fff!important;
 color:#111;font-family:Georgia,"Times New Roman",serif;line-height:1.45}
.lt-livro,.lt-sumario,.lt-final{padding-left:15mm;padding-right:15mm}
.lt-livro{margin:0;max-width:none;overflow-wrap:break-word;hyphens:auto}
:where(.lt-livro *){max-width:100%}
.lt-livro [style*="width"],.lt-livro [width]{max-width:100%!important}
.lt-livro p{orphans:2;widows:2}
.lt-livro h1,.lt-livro h2,.lt-livro h3,.lt-livro h4,.lt-livro h5,.lt-livro h6{break-after:avoid;line-height:1.25}
.lt-livro .lt-capitulo{break-before:page}
.lt-livro img{max-width:100%!important;max-height:165mm;height:auto!important;object-fit:contain}
.lt-livro figure,.lt-livro .figcenter,.lt-livro .figleft,.lt-livro .figright{max-width:100%!important;break-inside:avoid}
.lt-livro table{max-width:100%!important;font-size:.92em;overflow-wrap:anywhere}
.lt-livro pre{white-space:pre-wrap;font-size:.85em}
.lt-livro a{color:inherit!important;text-decoration:none!important}
.lt-livro .pagenum,.lt-livro .pageno,.lt-livro .pagenumber,.lt-livro .page-number{position:absolute;visibility:hidden;font-size:0}
.lt-capa{page:lt-capa;break-after:page;box-sizing:border-box;height:209mm;padding:34mm 18mm 16mm;display:flex;flex-direction:column;
 border-top:9mm solid #3d5a73;font-family:Georgia,serif}
.lt-capa .lt-autor{font-size:14pt;color:#333}
.lt-capa .lt-titulo{font-size:27pt;line-height:1.15;margin:9mm 0 4mm;font-weight:bold;overflow-wrap:anywhere}
.lt-capa .lt-longo{font-size:19pt}
.lt-capa .lt-sub{font-size:13pt;color:#444;line-height:1.35}
.lt-capa .lt-outros{font-size:10.5pt;color:#444;margin-top:8mm;line-height:1.5}
.lt-capa .lt-casa{margin-top:auto;font-size:10pt;letter-spacing:.04em;color:#3d5a73}
.lt-sumario{break-after:page}
.lt-sumario p{margin:.25em 0;text-indent:0}.lt-sumario a{color:inherit;text-decoration:none}
.lt-rotulo{font-size:15pt;font-weight:bold;margin:0 0 6mm}
.lt-final{break-before:page;font-size:10pt;line-height:1.5}.lt-final p{margin:0 0 3mm;text-indent:0}.lt-final a{color:#3d5a73}
"""


class RenderError(RuntimeError):
    pass


class LowMemory(RenderError):
    """O livro não tem culpa: tenta em outra noite, sem gastar tentativa."""


@dataclass(frozen=True)
class Imprint:
    """O que vai na capa e na página final."""

    title: str
    subtitle: str
    language: str
    authors: str
    others: tuple[str, ...]
    source_name: str
    source_url: str
    year: int | None
    rights: str
    made_on: date


def find_edge() -> Path:
    for variable in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        if folder := os.environ.get(variable):
            path = Path(folder) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
            if path.is_file():
                return path
    raise RenderError("O Microsoft Edge não foi encontrado.")


def _index(book: CleanBook) -> str:
    """Sumário próprio só quando o livro não traz um."""
    if book.has_own_index or not 3 <= len(book.headings) <= MAX_INDEX:
        return ""
    top = min(level for _, level, _ in book.headings)
    rows = "".join(f'<p style="padding-left:{min(3, level - top) * 1.2}em"><a href="#{escape(a)}">{escape(t)}</a></p>'
                   for a, level, t in book.headings)
    return f'<section class="lt-sumario" lang="pt"><p class="lt-rotulo">Sumário</p>{rows}</section>'


def build_page(book: CleanBook, imprint: Imprint) -> str:
    e = escape
    long = " lt-longo" if len(imprint.title) > 60 else ""
    cover = (
        f'<section class="lt-capa"><div class="lt-autor">{e(imprint.authors)}</div>'
        f'<div class="lt-titulo{long}">{e(imprint.title)}</div><div class="lt-sub">{e(imprint.subtitle)}</div>'
        f'<div class="lt-outros" lang="pt">{"<br>".join(e(o) for o in imprint.others)}</div>'
        '<div class="lt-casa" lang="pt">Leitorum · Biblioteca de livros livres</div></section>')
    year = f"<p>Ano da edição, segundo a fonte: {imprint.year}.</p>" if imprint.year else ""
    final = (
        '<section class="lt-final" lang="pt"><p class="lt-rotulo">Sobre este arquivo</p>'
        f"<p><b>{e(imprint.title)}</b>{', ' if imprint.authors else ''}{e(imprint.authors)}.</p>"
        f'<p>O texto e as imagens vieram do {e(imprint.source_name)}, com o nosso agradecimento: '
        f'<a href="{e(imprint.source_url)}">{e(imprint.source_url)}</a></p>{year}<p>{e(imprint.rights)}</p>'
        f"<p>PDF feito pelo Leitorum em {imprint.made_on:%d/%m/%Y}. O texto do livro não foi alterado; só a página "
        "de abertura e a licença da fonte ficaram de fora.</p>"
        '<p>Leia e baixe outros livros livres em <a href="https://leitorum.com/biblioteca">leitorum.com/biblioteca</a>.</p></section>')
    return (
        f'<!DOCTYPE html><html lang="{e(imprint.language)}"><head><meta charset="utf-8">'
        f'<meta http-equiv="Content-Security-Policy" content="{CSP}"><title>{e(imprint.title)}</title>'
        f"<style>@scope (.lt-livro){{{book.css}}}</style><style>{STYLE}</style></head><body>{cover}{_index(book)}"
        f'<main class="lt-livro">{book.body}</main>{final}</body></html>')


def time_limit(book: CleanBook) -> int:
    """Três minutos e mais um segundo a cada 10 mil letras de HTML.

    Medido em 2026-12-26: 48 s com 3,3 milhões e 190 s com 7,2 milhões; com a máquina ocupada, várias vezes mais.
    """
    return min(MAX_TIMEOUT, TIMEOUT + len(book.body) // 10_000)


def memory_needed(book: CleanBook) -> int:
    """Memória da conversão, em MB. Os links internos pesam tanto quanto o texto: uns 50 KB cada um."""
    # Medido no piloto: 1,44 GB com 2,6 milhões de letras, 0,95 GB com 1,7 milhão e uns 0,5 GB num romance comum.
    return 600 + book.chars // 2000 + book.body.count('href="#') // 20


def render(book: CleanBook, imprint: Imprint, folder: Path, *, edge: Path | None = None, timeout: int | None = None,
           roomy: Callable[[], bool] = resources.breathing_room) -> PdfInfo:
    """Gera ``livro.pdf`` em ``folder`` e confere se ele abre e tem páginas suficientes para o texto."""
    page, partial, target = folder / "impressao.html", folder / "livro.parte.pdf", folder / "livro.pdf"
    page.write_text(build_page(book, imprint), encoding="utf-8")
    partial.unlink(missing_ok=True)
    profile = Path(tempfile.mkdtemp(prefix="edge-", dir=folder))
    command = [
        str(edge or find_edge()), "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
        "--disable-extensions", "--disable-sync", "--disable-background-networking", "--disable-component-update",
        "--host-resolver-rules=MAP * ~NOTFOUND", "--proxy-server=127.0.0.1:9", f"--user-data-dir={profile}",
        "--no-pdf-header-footer", "--generate-pdf-document-outline", f"--print-to-pdf={partial}", page.resolve().as_uri(),
    ]
    flags = 0x4000 | 0x08000000 if os.name == "nt" else 0  # prioridade abaixo do normal, sem janela
    try:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, creationflags=flags)
        try:
            _wait(process, timeout or time_limit(book), roomy if memory_needed(book) >= BIG_BOOK_MB else lambda: True)
        finally:
            _stop(process)
        if not partial.is_file() or partial.stat().st_size == 0:
            raise RenderError("O Edge não gerou o PDF.")
        try:
            info = check_pdf(partial)
        except InvalidPdf as error:
            raise RenderError(str(error)) from error
        os.replace(partial, target)
        return info
    finally:
        shutil.rmtree(profile, ignore_errors=True)
        partial.unlink(missing_ok=True)


def _wait(process: subprocess.Popen, timeout: int, roomy: Callable[[], bool]) -> None:
    deadline, tight = time.monotonic() + timeout, 0
    while True:
        try:
            process.wait(1)
            return
        except subprocess.TimeoutExpired as error:
            if time.monotonic() >= deadline:
                raise RenderError(f"A conversão passou de {timeout} segundos.") from error
            tight = 0 if roomy() else tight + 1
            if tight >= TIGHT_SECONDS:
                raise LowMemory("A memória do computador ficou curta durante a conversão.") from error


def _stop(process: subprocess.Popen) -> None:
    """Encerra o Edge aberto aqui e os filhos dele, pelo número do processo."""
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True, creationflags=0x08000000)
    else:
        process.kill()
    process.wait(15)


def add_cover(pdf: Path, data: CoverData, target: Path) -> PdfInfo:
    """Põe a capa do site sobre a primeira página, que é a capa em texto: assim título e autor continuam pesquisáveis.

    Só acrescenta ao fim do arquivo; o resto do PDF, o sumário e o número de páginas não mudam.
    """
    from pypdf import PdfReader, PdfWriter, Transformation

    writer = PdfWriter(pdf, incremental=True)
    page = writer.pages[0]
    width, height = float(page.mediabox.width), float(page.mediabox.height)
    # A capa é 2:3 e a folha não: ela fica inteira, no centro, sobre um papel claro.
    cover = draw_cover(data, COVER_WIDTH)
    ratio = width / height
    sheet_height = round(max(cover.height, cover.width / ratio) * 1.06)
    sheet = Image.new("RGB", (round(sheet_height * ratio), sheet_height), COVER_PAPER)
    sheet.paste(cover, ((sheet.width - cover.width) // 2, (sheet.height - cover.height) // 2))
    output = BytesIO()
    sheet.save(output, "PDF", quality=85)
    layer = PdfReader(output).pages[0]
    page.merge_transformed_page(
        layer, Transformation().scale(width / float(layer.mediabox.width), height / float(layer.mediabox.height))
        .translate(float(page.mediabox.left), float(page.mediabox.bottom)))
    writer.write(target)
    try:
        return check_pdf(target)
    except InvalidPdf as error:
        raise RenderError(str(error)) from error


def too_short(info: PdfInfo, book: CleanBook) -> bool:
    return info.pages < book.chars / CHARS_PER_PAGE


def layout_alerts(pdf: Path, book: CleanBook) -> list[str]:
    """Confere o PDF pronto: letra encolhida (algo mais largo que a folha) e começo de linha cortado."""
    from pypdf import PdfReader

    pages = PdfReader(pdf).pages
    alerts = []
    sizes: list[float] = []

    def measure(text, cm, tm, _font, size):
        if text.strip():
            sizes.append(abs(size * tm[3] * cm[3]) or abs(size * tm[0] * cm[0]))

    last = pages[len(pages) - 1].extract_text(visitor_text=measure) or ""
    if "Sobre este arquivo" in last and sizes and max(sizes) < 0.9 * LABEL_POINTS:
        alerts.append("O texto saiu encolhido: há algo mais largo do que a folha.")
    words = set(re.findall(r"[^\W\d_]+", re.sub(r"<[^>]+>", " ", unescape(book.body)).lower()))
    endings = {w[n:] for w in words for n in (1, 2, 3) if len(w) - n >= 3}
    lines = cut = 0
    step = max(1, len(pages) // 40)
    for page in range(1, len(pages) - 1, step):
        previous = ""
        for line in (pages[page].extract_text() or "").splitlines():
            found = re.match(r"\s*([^\W\d_]{3,})\b", line)
            # Chinês, japonês e tailandês não separam palavras com espaço: ali a comparação não diz nada.
            if found and not re.search(r"[\u0e00-\u0eff\u2e80-\u9fff\uf900-\ufaff]", found[1]) and not previous.rstrip().endswith(("-", "\u2010", "\u00ad")):
                lines += 1
                cut += found[1].lower() not in words and found[1].lower() in endings
            previous = line
    if cut >= 3 and cut > lines * 0.01:
        alerts.append("Há palavras cortadas no começo das linhas.")
    return alerts
