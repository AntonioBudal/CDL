"""EXP-046 — testes com dados fictícios: linhas limpas a partir da transcrição de edição (TEI do
FLY, HTML do LdoD), ligação entre o trecho alinhado e a linha da fonte, e validação da tabela de
procedência. Rodar a partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-046-busca-portugues-moderno/tests -q``"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp046_{name}", ROOT / "harness" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sources = _load("sources")

TEI = """<TEI><teiHeader><title>Livro de Teste</title></teiHeader><text><body>
<pb n="1"/><p>Capítulo um da carta<lb/>segunda <del>linha</del> riscada<lb/>
terceira linha <add place="above">acima</add><lb/>para o senhor [N] de [L]<lb/>
quarta linha <hi rend="underline">sublinhada</hi><note>nota do editor</note><lb/>
<pb n="2"/>quinta <supplied>con</supplied>jetura<lb/>sexta &amp; última</p></body></text></TEI>"""

HTML = """<html><body><h4 class="text-center">Título do fragmento</h4><div class="well">
<p class="text-xs-left">Primeira linha limpa<br>outra <del>palavra</del> riscada<br>
linha com <span style="color: rgb(0,0,255);">inserção</span><br></p><hr>
<p class="text-xs-left">página dois<sub>x</sub><br>última linha boa<br></p></div></body></html>"""


def test_fly_pages_split_and_flag_dirty_lines():
    pages = sources.fly_pages(TEI)
    assert len(pages) == 2
    first = pages[0]
    assert first[0] == ("Capítulo um da carta", True)
    assert first[1] == ("segunda riscada", False)  # riscado: fora
    assert first[2][1] is False  # acréscimo na entrelinha: fora
    assert first[3][1] is False  # nome trocado por [N]: a imagem foi rasurada
    assert first[4] == ("quarta linha sublinhada", True)  # sublinhado fica; nota do editor sai
    assert pages[1][0][1] is False  # conjetura do editor
    assert pages[1][1] == ("sexta & última", True)


def test_fly_text_before_first_page_break_belongs_to_page_one():
    tei = (
        "<body><opener>Lisboa, dia um</opener><pb n='1'/>linha um<lb/><pb n='2'/>linha dois</body>"
    )
    pages = sources.fly_pages(tei)
    assert [[text for text, _ in page] for page in pages] == [
        ["Lisboa, dia um", "linha um"],  # fim de bloco da carta também quebra a linha
        ["linha dois"],
    ]


def test_ldod_pages_split_and_flag_dirty_lines():
    pages = sources.ldod_pages(HTML)
    assert [len(p) for p in pages] == [3, 2]
    assert pages[0][0] == ("Primeira linha limpa", True)
    assert pages[0][1][1] is False and pages[0][2][1] is False
    assert pages[1][0][1] is False  # marca de substituição
    assert pages[1][1] == ("última linha boa", True)


def test_link_aligned_parts_to_clean_source_lines():
    lines = [("um dois três", True), ("quatro cinco", False), ("seis sete oito", True)]
    text, spans = sources.page_text(lines)
    assert text == "um dois três quatro cinco seis sete oito"
    parts = ["um dois três", "quatro cinco", "seis sete oito"]
    assert sources.link(text, spans, parts) == [0, None, 2]  # a do meio é suja
    # um trecho que cobre duas linhas da fonte não vale
    assert sources.link(text, spans, ["um dois três quatro cinco", "", "seis sete"]) == [
        None,
        None,
        None,
    ]


def test_link_by_raw_bounds_uses_source_line_breaks():
    lines = [("um dois três", True), ("quatro cinco", False), ("seis sete oito nove", True)]
    _, spans = sources.page_text(lines)  # (0,12) (13,25) (26,45)
    bounds = [(1, 11), (13, 24), (27, 44), (27, 44)]  # perto das quebras; a última repete
    assert sources.link_by_bounds(spans, bounds) == [0, None, 2, None]
    assert sources.link_by_bounds(spans, [(0, 20)]) == [None]  # fim longe de qualquer quebra


def test_fontes_json_is_valid():
    table = json.loads((ROOT / "fontes.json").read_text(encoding="utf-8"))
    assert sources.check_table(table) == []
    broken = {
        "fontes": [{"id": "x", "decisao": "excluida"}],
        **{k: table[k] for k in ("decisoes",)},
    }
    assert sources.check_table(broken)  # campos faltando e exclusão sem motivo
