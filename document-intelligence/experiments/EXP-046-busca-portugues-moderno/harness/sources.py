"""EXP-046 — texto de edição → linhas da fonte, cada uma marcada como limpa ou suja.

Uma linha é **suja** quando a imagem não mostra exatamente o texto transcrito: riscado, acréscimo
na entrelinha, lacuna, leitura incerta, conjetura do editor, nome rasurado (``[N]``, ``[L]``,
``[D]`` no FLY) ou marca de substituição. Linhas sujas entram no texto da página, para o
alinhamento forçado não se perder, mas nunca viram rótulo de treino.

* FLY: XML-TEI, página por ``<pb/>``, linha por ``<lb/>`` ou fim de parágrafo.
* LdoD: HTML da transcrição autoral, página por ``<hr>``, linha por ``<br>`` ou fim de parágrafo.

Funções puras, sem rede nem imagem.
"""

from __future__ import annotations

import html
import re

Line = tuple[str, bool]

PLACEHOLDER = re.compile(r"\[[NLD]\]")
TEI_DIRTY = re.compile(r"<(del|add|gap|unclear|supplied)\b")
TEI_PAGE = re.compile(r"<pb\b[^>]*>")
TEI_LINE = re.compile(
    r"<lb\b[^>]*>|</(?:p|opener|closer|salute|dateline|address|addrLine|signed|head)>"
)
LDOD_DIRTY = re.compile(r"<(del|sub|sup|small)\b|<span\b[^>]*style")
LDOD_PAGE = re.compile(r"<hr\b[^>]*>")
LDOD_LINE = re.compile(r"<br\b[^>]*>|</p>")
DELETED = re.compile(r"<del\b.*?</del>", re.S)
TAG = re.compile(r"<[^>]+>")

REQUIRED = (
    "id",
    "nome",
    "url",
    "canal",
    "lingua",
    "epoca",
    "manuscrito",
    "transcricao",
    "licenca",
    "evidencia",
    "situacao_proposta",
    "acesso",
    "volume_estimado",
    "decisao",
    "motivo",
)
STATUSES = ("APPROVED", "EXPERIMENT_ONLY", "PENDING_REVIEW", "REJECTED", "BLOCKED")


def _text(segment: str) -> str:
    plain = html.unescape(TAG.sub("", DELETED.sub("", segment)))
    return " ".join(plain.split())


def _lines(chunk: str, splitter: re.Pattern, dirty: re.Pattern, placeholder: bool) -> list[Line]:
    out = []
    for segment in splitter.split(chunk):
        text = _text(segment)
        if not text:
            continue
        clean = not dirty.search(segment) and not (placeholder and PLACEHOLDER.search(text))
        out.append((text, clean))
    return out


def _pages(chunks: list[str], splitter, dirty, placeholder) -> list[list[Line]]:
    pages = [_lines(c, splitter, dirty, placeholder) for c in chunks]
    if pages and not pages[0]:
        pages = pages[1:]  # o que vem antes da primeira quebra de página, se vazio
    return pages


def fly_pages(xml: str) -> list[list[Line]]:
    body = xml[xml.find("<body") :] if "<body" in xml else xml
    body = re.sub(r"<note\b.*?</note>", "", body, flags=re.S)  # nota do editor não está na imagem
    chunks = TEI_PAGE.split(body)
    if len(chunks) > 1:  # o que vem antes do primeiro <pb/> (cabeçalho da carta) é da página 1
        chunks = [chunks[0] + chunks[1], *chunks[2:]]
    return [_lines(c, TEI_LINE, TEI_DIRTY, placeholder=True) for c in chunks]


def ldod_pages(page_html: str) -> list[list[Line]]:
    body = re.sub(r"<h4\b.*?</h4>", "", page_html, flags=re.S)  # título do fragmento
    return _pages(LDOD_PAGE.split(body), LDOD_LINE, LDOD_DIRTY, placeholder=False)


def page_text(lines: list[Line]) -> tuple[str, list[tuple[int, int, bool]]]:
    """Texto da página (linhas unidas por espaço) e o intervalo de cada linha nele."""
    spans, parts, position = [], [], 0
    for text, clean in lines:
        spans.append((position, position + len(text), clean))
        parts.append(text)
        position += len(text) + 1
    return " ".join(parts), spans


def link(text: str, spans: list[tuple[int, int, bool]], parts: list[str]) -> list[int | None]:
    """Para cada trecho alinhado (na ordem das linhas detectadas), o índice da linha da fonte que
    ele cobre exatamente, se ela for limpa; ``None`` se cobre pedaço, mais de uma linha, ou linha
    suja."""
    bounds = {(b, e): k for k, (b, e, _) in enumerate(spans)}
    out, cursor = [], 0
    for part in parts:
        if not part:
            out.append(None)
            continue
        begin = text.find(part, cursor)
        if begin < 0:
            out.append(None)
            continue
        cursor = begin + len(part)
        k = bounds.get((begin, cursor))
        out.append(k if k is not None and spans[k][2] else None)
    return out


def link_by_bounds(
    spans: list[tuple[int, int, bool]],
    bounds: list[tuple[int, int]],
    slack_min: int = 3,
    slack_share: float = 0.15,
) -> list[int | None]:
    """Variante para fonte com quebra de linha: cada linha detectada, pelas fronteiras **brutas**
    do alinhamento (sem levar ao limite de palavra), fica com a linha da fonte cujo começo e fim
    caem perto delas (folga de ``max(slack_min, slack_share × tamanho)``), se ela for limpa e
    ainda não tiver dono."""
    out, used = [], set()
    for begin, end in bounds:
        best = None
        for k, (b, e, _clean) in enumerate(spans):
            slack = max(slack_min, round(slack_share * (e - b)))
            if abs(b - begin) <= slack and abs(e - end) <= slack:
                best = k
                break
        if best is None or best in used or not spans[best][2]:
            out.append(None)
            continue
        used.add(best)
        out.append(best)
    return out


def check_table(table: dict) -> list[str]:
    """Erros da tabela de procedência (vazia se estiver tudo certo)."""
    errors = []
    allowed = set(table.get("decisoes", []))
    for entry in table.get("fontes", []):
        name = entry.get("id", "?")
        errors += [f"{name}: falta {f}" for f in REQUIRED if f not in entry]
        if entry.get("decisao") not in allowed:
            errors.append(f"{name}: decisão inválida")
        status = str(entry.get("situacao_proposta", ""))
        if status and not status.startswith(STATUSES) and status not in ("—", "como no catálogo"):
            errors.append(f"{name}: situação inválida")
        if "motivo" in entry and not str(entry["motivo"]).strip():
            errors.append(f"{name}: motivo vazio")
    return errors
