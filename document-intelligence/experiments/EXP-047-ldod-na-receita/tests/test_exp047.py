"""EXP-047 — testes com dados fictícios: lista de documentos do LdoD, identificador da transcrição
na página da testemunha, documento elegível, filtro de datilografado e tamanho das listas. Rodar a
partir de ``document-intelligence/``:
``uv run pytest experiments/EXP-047-ldod-na-receita/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp047_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ldod = _load("ldod")
prepare = _load("prepare")

LIST_HTML = """<table><tr><th>Documentos</th></tr>
<tr><td>BNP/1</td><td> <a href="/fragments/fragment/Fr001/inter/Fr001_WIT_MS_Fr001a_000"> Livro
de Teste</a> </td><td></td><td>Manuscrito(PEN)<br></td><td>Não</td><td>Folha</td><td>Papel</td>
<td>1</td><td>10cm</td><td><a href="/facs/a-1.jpg">(1) A</a><br>
<a href="/facs/a-2.jpg">(2) A</a></td></tr>
<tr><td>BNP/2</td><td><a href="/fragments/fragment/Fr002/inter/Fr002_WIT_TS_Fr002a_000">Capítulo
1</a></td><td></td><td>Datiloscrito(BLACK_INK)</td><td>Não</td><td>Folha</td><td>Papel</td>
<td>1</td><td>10cm</td><td><a href="/facs/b-1.jpg">(1) B</a></td></tr>
<tr><td>BNP/3</td><td><a href="/fragments/fragment/Fr003/inter/Fr003_WIT_MS_Fr003a_000">Sem
imagem</a></td><td></td><td>Manuscrito()</td><td>Não</td><td>Folha</td><td>Papel</td>
<td>1</td><td>10cm</td><td></td></tr></table>"""

WITNESS_HTML = """<table><tr><td><input type="checkbox" name="111" value="111" /></td></tr>
<tr><td> <input type="checkbox" name="281745559650782" value="281745559650782" checked /> </td></tr>
</table>"""


def test_documents_keep_only_manuscripts_with_facsimiles():
    docs = ldod.documents(LIST_HTML)
    assert docs == [
        {
            "wit": "/fragments/fragment/Fr001/inter/Fr001_WIT_MS_Fr001a_000",
            "type": "Manuscrito(PEN)",
            "facs": ["/facs/a-1.jpg", "/facs/a-2.jpg"],
        }
    ]


def test_interp_id_is_the_checked_witness():
    assert ldod.interp_id(WITNESS_HTML) == "281745559650782"
    assert ldod.interp_id("<p>sem caixa</p>") is None


def test_eligible_and_typed():
    assert ldod.eligible(text_pages=2, facsimiles=2)
    assert not ldod.eligible(text_pages=3, facsimiles=4)
    assert not ldod.eligible(text_pages=0, facsimiles=0)
    assert ldod.typed(page_cer=0.08, limit=0.25)
    assert not ldod.typed(page_cer=0.58, limit=0.25)


def test_list_sizes():
    assert prepare.sizes(3200) == {
        "L1": {"ufpr-bfl": 3000, "ldod-uc": 3000, "gnhk": 2000},
        "L2": {"ldod-uc": 3200, "gnhk": 1067},
    }
    small = prepare.sizes(2400)  # LdoD abaixo de 3 mil: a BFL completa as 6 mil de português
    assert small["L1"] == {"ufpr-bfl": 3600, "ldod-uc": 2400, "gnhk": 2000}
    assert small["L2"] == {"ldod-uc": 2400, "gnhk": 800}
