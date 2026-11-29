"""EXP-047 — funções puras sobre as páginas do Arquivo LdoD: documentos manuscritos da lista de
fontes, identificador interno da transcrição autoral na página da testemunha, documento elegível
(uma imagem por página transcrita) e filtro de página datilografada pelo CER do leitor atual.
Sem rede nem imagem."""

from __future__ import annotations

import re

ROW = re.compile(r"<tr\b.*?</tr>", re.S)
CELL = re.compile(r"<td\b.*?</td>", re.S)
HREF = re.compile(r'href="([^"]+)"')
CHECKED = re.compile(r"<input\b[^>]*>", re.S)


def documents(list_html: str) -> list[dict]:
    """Documentos marcados como manuscrito, com o link da transcrição e os fac-símiles em ordem."""
    out = []
    for row in ROW.findall(list_html):
        cells = CELL.findall(row)
        if len(cells) < 10:
            continue
        kind = " ".join(re.sub(r"<[^>]+>", " ", cells[3]).split())
        if not kind.startswith("Manuscrito"):
            continue
        links = HREF.findall(cells[1])
        facs = [h for h in HREF.findall(cells[-1]) if h.startswith("/facs/")]
        if links and facs:
            out.append({"wit": links[0], "type": kind, "facs": facs})
    return out


def interp_id(witness_html: str) -> str | None:
    """Valor da caixa marcada na página da testemunha: é a própria testemunha aberta."""
    for tag in CHECKED.findall(witness_html):
        if 'type="checkbox"' in tag and re.search(r"\bchecked\b", tag):
            value = re.search(r'value="(\d+)"', tag)
            if value:
                return value.group(1)
    return None


def eligible(text_pages: int, facsimiles: int) -> bool:
    return text_pages > 0 and text_pages == facsimiles


def typed(page_cer: float, limit: float) -> bool:
    """Página datilografada: o leitor atual a lê muito melhor que a letra de Pessoa."""
    return page_cer < limit
