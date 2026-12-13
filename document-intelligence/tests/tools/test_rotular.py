"""EXP-063 — protótipo do rotulador: fila por incerteza, aprovação no catálogo com a licença da
origem, descarte e tempos. Só dados fictícios, catálogo descartável."""

from __future__ import annotations

import json

import pytest

from tests.tools.test_catalogo import line_png
from tools.catalogo import Catalog
from tools.rotular import fila
from tools.rotular.store import Session


def test_queue_orders_by_confidence_and_checks_fields():
    entries = [
        {"item": "f:1", "rascunho": "a", "confianca": 0.2, "pre_rotulador": "P1"},
        {"item": "f:2", "rascunho": "b", "confianca": 0.9, "pre_rotulador": "P1"},
        {"item": "f:3", "rascunho": "c", "confianca": 0.9, "pre_rotulador": "P1"},
    ]
    assert [e["item"] for e in fila.build(entries)] == ["f:2", "f:3", "f:1"]
    with pytest.raises(ValueError):
        fila.build([{"item": "f:1", "rascunho": "a", "confianca": 0.5}])
    with pytest.raises(ValueError):
        fila.build(
            [{"item": "sem-fonte", "rascunho": "a", "confianca": 0.5, "pre_rotulador": "P1"}]
        )


@pytest.fixture
def session(tmp_path):
    catalog = Catalog(tmp_path / "dados")
    catalog.add_source(
        "fonte-a",
        name="Fonte A fictícia",
        url="https://exemplo.org/a",
        license="CC-BY-NC-4.0",
        conditions=["by", "nc"],
        status="APPROVED",
        access="api",
    )
    for k in range(3):
        catalog.ingest_line("fonte-a", f"l{k}", image=line_png(k), text=f"linha ficticia {k}")
    catalog.flush()
    queue = fila.build(
        [
            {
                "item": f"fonte-a:l{k}",
                "rascunho": f"linha ficticia {k}",
                "confianca": c,
                "pre_rotulador": "P1",
            }
            for k, c in enumerate((0.5, 0.9, 0.7))
        ]
    )
    yield Session(catalog, queue, tmp_path / "trabalho" / "registro.jsonl")
    catalog.close()


def test_approve_creates_item_with_origin_license(session):
    assert [e["item"] for e in session.pending()] == ["fonte-a:l1", "fonte-a:l2", "fonte-a:l0"]
    new_id = session.approve("fonte-a:l1", "linha corrigida", 4.2)
    item = session.catalog.item(new_id)
    source = session.catalog.source("rotulador-fonte-a")
    assert item["text"] == "linha corrigida"
    assert item["license"] == "CC-BY-NC-4.0" and item["status"] == "APPROVED"
    assert source["license"] == "CC-BY-NC-4.0" and source["conditions"] == "by,nc"
    assert json.loads(item["extra"]) == {"origem": "fonte-a:l1", "pre_rotulador": "P1"}
    assert item["sha256"]
    assert [e["item"] for e in session.pending()] == ["fonte-a:l2", "fonte-a:l0"]


def test_discard_and_summary_log_only_numbers(session):
    session.approve("fonte-a:l1", "linha ficticia 1", 2.0)
    session.discard("fonte-a:l2", 1.0)
    log = session.log_path.read_text("utf-8")
    assert "ficticia" not in log  # o registro não guarda texto
    summary = session.summary()
    assert summary == {
        "feitas": 2,
        "aprovadas": 1,
        "editadas": 0,
        "descartadas": 1,
        "segundos": 3.0,
        "por_hora": 1200.0,
        "faltam": 1,
    }
    with pytest.raises(ValueError):
        session.approve("fonte-a:l0", "   ", 1.0)
    # retomada: uma sessão nova lê o registro
    again = Session(session.catalog, session.queue, session.log_path)
    assert [e["item"] for e in again.pending()] == ["fonte-a:l0"]


def test_queue_from_drafts():
    drafts = {
        "ldod": [{"id": "f:1", "hyp": "a", "conf": 0.1}, {"id": "f:2", "hyp": "b", "conf": 0.8}]
    }
    queue = fila.from_drafts(drafts, "ldod", "P1")
    assert [e["item"] for e in queue] == ["f:2", "f:1"]
    assert queue[0] == {"item": "f:2", "rascunho": "b", "confianca": 0.8, "pre_rotulador": "P1"}


def test_server_round_trip(session):
    import threading
    import urllib.request

    from tools.rotular.server import make_server

    root = session.catalog.root
    served = Session(lambda: Catalog(root), session.queue, session.log_path)
    httpd = make_server(served, port=0)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"

    def call(path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(
            base + path, data=data, headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(request) as response:
            return response.status, response.read()

    try:
        status, raw = call("/api/proxima")
        payload = json.loads(raw)
        assert status == 200 and payload["linha"]["item"] == "fonte-a:l1"
        status, png = call(f"/img?i={payload['linha']['indice']}")
        assert status == 200 and png[:4] == b"\x89PNG"
        _, raw = call(
            "/api/aprovar", {"item": "fonte-a:l1", "texto": "linha ficticia 1", "segundos": 3}
        )
        assert json.loads(raw)["linha"]["item"] == "fonte-a:l2"
        _, raw = call("/api/descartar", {"item": "fonte-a:l2", "segundos": 1})
        assert json.loads(raw)["resumo"]["faltam"] == 1
        status, _ = call("/")
        assert status == 200
    finally:
        httpd.shutdown()
        httpd.server_close()
    # a aprovação feita pelo servidor está no catálogo
    assert session.catalog.item("rotulador-fonte-a:l1")["text"] == "linha ficticia 1"
