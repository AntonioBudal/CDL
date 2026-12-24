"""Coletor (spec 131), administração: só administradores, simulação em outro processo, aprovação e fila de assuntos."""
from __future__ import annotations

import pytest

from app.library.collector.settings import SourceState, get_source_state, save_source_state
from app.routers import library_collector
from tests.collector_support import candidate, lab, library, library_template  # noqa: F401
from tests.library_support import ADMIN, READER

BASE = "/api/admin/biblioteca/coletor"


@pytest.fixture
def started(monkeypatch):
    calls = []
    monkeypatch.setattr(library_collector, "start_simulation", lambda: calls.append(1))
    return calls


@pytest.mark.parametrize("method,path", [("get", ""), ("put", "/configuracao"), ("post", "/religar"), ("post", "/simular"),
                                         ("get", "/assuntos"), ("post", "/assuntos")])
def test_so_administrador(library, started, method, path):  # noqa: F811
    for headers, expected in ((None, 401), (READER, 403)):
        assert getattr(library.client, method)(BASE + path, headers=headers).status_code == expected
    assert started == []


def test_estado_configuracao_e_aprovacao_do_piloto(lab):
    client = lab.library.client
    lab.configure(auto_publish=False)
    lab.codes(1, 2)
    state = client.get(BASE, headers=ADMIN).json()
    assert state["waiting_approval"] == 2 and state["total_stages"] == {"conferencia": 2} and state["last_run"]["kind"] == "pedido"
    assert state["goals"]["pt"] == 30 and sum(state["goals"].values()) == 100
    settings = state["settings"]
    for bad in ({"pause_seconds": 1}, {"start_hour": 6, "end_hour": 6}, {"weights": {}}, {"weekly_goal": 0}):
        assert client.put(f"{BASE}/configuracao", headers=ADMIN, json={**settings, **bad}).status_code == 422
    state = client.put(f"{BASE}/configuracao", headers=ADMIN, json={**settings, "auto_publish": True, "weekly_goal": 50}).json()
    assert state["total_stages"] == {"publicada": 2} and state["waiting_approval"] == 0 and state["settings"]["weekly_goal"] == 50
    assert client.get("/api/biblioteca/obras").json()["total"] == 2


def test_pdf_em_conferencia_so_abre_para_o_administrador(lab):
    client = lab.library.client
    lab.configure(auto_publish=False)
    lab.codes(1)
    row = client.get("/api/admin/biblioteca/obras?estado=conferencia", headers=ADMIN).json()["items"][0]
    url = f"/api/admin/biblioteca/obras/{row['id']}/arquivo"
    answer = client.get(url, headers=ADMIN)
    assert answer.status_code == 200 and answer.content.startswith(b"%PDF") and "no-store" in answer.headers["cache-control"]
    assert client.get(url).status_code == 401 and client.get(url, headers=READER).status_code == 403
    public = client.get(f"/api/admin/biblioteca/obras/{row['id']}", headers=ADMIN).json()["file"]["url"]
    assert client.get(public).status_code == 404
    assert client.post(f"/api/admin/biblioteca/obras/{row['id']}/retirar", headers=ADMIN, json={"reason": "Formatação ruim"}).status_code == 200
    assert client.get(BASE, headers=ADMIN).json()["total_stages"] == {"recusada": 1}


def test_simulacao_e_religar(lab, started):
    client = lab.library.client
    assert client.post(f"{BASE}/simular", headers=ADMIN).status_code == 202 and started == [1]
    with lab.library.session() as s:
        save_source_state(s, "gutenberg", SourceState(blocked=True, reason="403"))
        s.commit()
        lab.collector(s).simulate()
    state = client.get(BASE, headers=ADMIN).json()
    assert state["blocked"] and state["simulation"]["report"]["escolhidos_por_lingua"] == {"pt": 5} and not state["simulation"]["running"]
    assert client.post(f"{BASE}/religar", headers=ADMIN).json()["blocked"] is False
    with lab.library.session() as s:
        assert get_source_state(s, "gutenberg").blocked is False


def test_fila_de_assuntos_publica_quem_so_esperava_categoria(lab):
    client = lab.library.client
    lab.books = [candidate(1, subjects=[("lcsh", "Assunto Fictício")])]
    lab.codes(1)
    assert client.get(f"{BASE}/assuntos", headers=ADMIN).json() == [{"scheme": "lcsh", "value": "Assunto Fictício", "books": 1}]
    with lab.library.session() as s:
        term = lab.library.term(s, "categoria", "economia")
    body = {"scheme": "lcsh", "value": "Assunto Fictício", "term_ids": [999_999]}
    assert client.post(f"{BASE}/assuntos", headers=ADMIN, json=body).status_code == 422
    assert client.post(f"{BASE}/assuntos", headers=ADMIN, json={**body, "term_ids": [term]}).json() == {"reclassified": 1, "published": 1}
    assert client.get(f"{BASE}/assuntos", headers=ADMIN).json() == []
