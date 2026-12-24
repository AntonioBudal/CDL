"""Spec 130: leitura sem login, entrega dos arquivos, páginas para buscadores e administração."""
from __future__ import annotations

import json
import re
from datetime import timedelta

import pytest
from sqlalchemy import select

from app.db.types import utc_now
from app.library import catalog
from app.library.delivery import DeliveryLimiter, limiter
from app.library.models import RemovalRequest
from tests.library_support import ADMIN, READER, library, library_template, make_pdf  # noqa: F401

API, ADM = "/api/biblioteca", "/api/admin/biblioteca"
WORK = {"title": "Livro Novo", "language": "pt", "people": [{"name": "Ana Fictícia", "death_year": 1900}]}


def file_url(library, work_id):
    return library.client.get(f"{API}/obras/{work_id}").json()["file"]["url"]


def public_paths(library, work_id):
    work = library.client.get(f"{API}/obras/{work_id}").json()
    return [
        f"{API}/estado", f"{API}/inicio", f"{API}/obras", f"{API}/obras?q=genealogy&tema=genealogia",
        f"{API}/sugestoes?q=genea", f"{API}/obras/{work_id}", f"{API}/termos/tema/genealogia",
        "/biblioteca", "/biblioteca/sobre", "/biblioteca/tema/genealogia", "/biblioteca/categoria/historia",
        f"/biblioteca/obra/{work['slug']}", f"/biblioteca/obra/{work['slug']}/ler", "/biblioteca/sitemap.xml",
        work["file"]["url"], work["file"]["url"] + "?baixar=1",
        f"{work['cover']}-240.webp", f"{work['cover']}-600.webp",
    ]


# ---------------------------------------------------------------------------------------------- sem login

def test_everything_public_works_without_account_cookie_or_acervo(library):
    """SC-007 e SC-008: percorre tudo sem sessão, com REQUIRE_AUTH ligado."""
    work_id = library.add("Famílias", ["categoria:genealogia-familia", "tema:genealogia"])
    library.acervo_queries.clear()
    paths = public_paths(library, work_id)
    for path in paths:
        response = library.client.get(path, follow_redirects=False, headers={"accept": "text/html,*/*"})
        assert response.status_code == 200, (path, response.status_code)
        assert "set-cookie" not in response.headers, path
    response = library.client.post(f"{API}/pedidos-de-remocao", json={
        "work_id": work_id, "reason": "outro", "message": "Pedido fictício de teste."})
    assert response.status_code == 201 and "set-cookie" not in response.headers
    assert library.acervo_queries == []


def test_every_public_route_is_covered_by_the_sweep(library):
    routes = {r.path for r in library.client.app.routes
              if getattr(r, "path", "").startswith(("/api/biblioteca", "/biblioteca"))}
    known = {f"{API}/{x}" for x in ("estado", "inicio", "obras", "sugestoes", "obras/{work_id}", "termos/{kind}/{slug}",
                                    "pedidos-de-remocao", "obras/{work_id}/capa/{key}-{width}.webp",
                                    "obras/{work_id}/texto", "obras/{work_id}/texto/{part}", "obras/{work_id}/texto/imagens/{name}")}
    known |= {"/biblioteca", "/biblioteca/sobre", "/biblioteca/{kind}/{slug}", "/biblioteca/sitemap.xml",
              "/biblioteca/arquivo/{file_id}/{name}.pdf"}
    if routes:  # versões do FastAPI que agrupam rotas não as expõem aqui; o esquema abaixo cobre a API
        assert routes <= known
    api = {p for p in library.client.app.openapi()["paths"] if p.startswith("/api/biblioteca")}
    assert api == {k for k in known if k.startswith("/api")}


def test_library_off_hides_everything(library, monkeypatch):
    work_id = library.add("Famílias", ["categoria:genealogia-familia", "tema:genealogia"])
    paths = public_paths(library, work_id)
    monkeypatch.setenv("LEITORUM_LIBRARY", "off")
    assert library.client.get(f"{API}/estado").json() == {"enabled": False, "available": False}
    for path in paths[1:]:
        response = library.client.get(path, headers={"accept": "text/html,*/*"})
        if path.endswith("/ler"):
            assert "noindex" in response.headers["x-robots-tag"]  # só a casca da interface
            continue
        assert response.status_code == 404, path
        assert "Famílias" not in response.text
    assert library.client.get(f"{ADM}/resumo", headers=ADMIN).status_code == 404
    assert "biblioteca" not in library.client.get("/robots.txt").text


# ---------------------------------------------------------------------------------------------- arquivo

def test_file_ranges_names_and_headers(library):
    pdf = make_pdf(5, "faixas")
    url = file_url(library, library.add("Memórias & Contos", pdf=pdf))
    assert url.endswith("/ana-ficticia-memorias-contos.pdf")
    whole = library.client.get(url)
    assert whole.content == pdf and whole.headers["content-type"] == "application/pdf"
    assert whole.headers["content-disposition"].startswith("inline") and whole.headers["accept-ranges"] == "bytes"
    assert whole.headers["cache-control"] == "private, max-age=3600"
    assert whole.headers["x-content-type-options"] == "nosniff" and "noindex" in whole.headers["x-robots-tag"]
    part = library.client.get(url, headers={"range": "bytes=10-19"})
    assert part.status_code == 206 and part.content == pdf[10:20]
    assert part.headers["content-range"] == f"bytes 10-19/{len(pdf)}"
    assert library.client.get(url, headers={"range": f"bytes={len(pdf) + 5}-"}).status_code == 416
    assert library.client.head(url).headers["content-length"] == str(len(pdf))
    assert library.client.get(url + "?baixar=1").headers["content-disposition"].startswith("attachment")


def test_only_explicit_downloads_are_counted(library):
    work_id = library.add()
    url = file_url(library, work_id)
    library.client.get(url)
    library.client.head(url + "?baixar=1")
    library.client.get(url + "?baixar=1", headers={"range": "bytes=50-60"})
    library.client.get(url + "?baixar=1")
    assert library.client.get(f"{ADM}/obras/{work_id}", headers=ADMIN).json()["downloads"] == 1


def test_withdrawn_book_disappears_everywhere(library):
    work_id = library.add("Livro Retirado", ["categoria:genealogia-familia", "tema:genealogia"])
    work = library.client.get(f"{API}/obras/{work_id}").json()
    page = f"/biblioteca/obra/{work['slug']}"
    assert page in library.client.get("/biblioteca/sitemap.xml").text
    response = library.client.post(f"{ADM}/obras/{work_id}/retirar", headers=ADMIN, json={"reason": "Teste"})
    assert response.status_code == 200
    for path in (page, f"{API}/obras/{work_id}", work["file"]["url"], "/biblioteca/tema/genealogia"):
        gone = library.client.get(path)
        assert gone.status_code == 404 and "Livro Retirado" not in gone.text, path
    assert page not in library.client.get("/biblioteca/sitemap.xml").text
    assert library.client.get(f"{API}/obras?q=retirado").json()["total"] == 0


def test_visitor_limit_never_cuts_an_open_book(library, monkeypatch):
    monkeypatch.setenv("LEITORUM_LIBRARY_HOURLY_BOOKS", "2")
    urls = [file_url(library, library.add(f"Livro {n}")) for n in range(3)]
    assert [library.client.get(u).status_code for u in urls] == [200, 200, 429]
    blocked = library.client.get(urls[2])
    assert 0 < int(blocked.headers["retry-after"]) <= 3600
    assert library.client.get(urls[0]).status_code == 200


def test_daily_limit_and_ranges_count_real_bytes(library, monkeypatch):
    urls = [file_url(library, library.add(f"Livro {n}")) for n in range(2)]
    library.client.get(urls[0], headers={"range": "bytes=0-99"})
    assert limiter._bytes == 100
    monkeypatch.setenv("LEITORUM_LIBRARY_DAILY_BYTES", "100")
    assert library.client.get(urls[1]).status_code == 429
    assert library.client.get(urls[0]).status_code == 200


def test_limiter_forgets_visitors_after_one_hour(monkeypatch):
    clock = [1_000_000.0]
    monkeypatch.setattr("app.library.delivery.time.time", lambda: clock[0])
    item = DeliveryLimiter()
    assert item.retry_after("192.0.2.1", 1) is None
    clock[0] += 3601
    assert item.retry_after("192.0.2.2", 1) is None
    assert list(item._visitors) == ["192.0.2.2"]


def test_missing_file_on_disk_is_explained(library):
    work_id = library.add()
    url = file_url(library, work_id)
    next((library.folder / "arquivos").rglob("*.pdf")).unlink()
    assert library.client.get(url).status_code == 404
    assert library.client.get(f"{API}/obras/{work_id}").json()["file"] is None
    assert library.client.get(f"{ADM}/obras/{work_id}", headers=ADMIN).json()["file_missing"] is True
    assert library.client.get(f"{ADM}/resumo", headers=ADMIN).json()["missing_files"] == [work_id]


# ---------------------------------------------------------------------------------------------- páginas

def test_work_page_has_escaped_metadata(library):
    title = 'Livro <script>alert(1)</script> \\1 "aspas"'
    work_id = library.add(title, description="</script><img src=x onerror=alert(2)>", language="en")
    slug = library.client.get(f"{API}/obras/{work_id}").json()["slug"]
    response = library.client.get(f"/biblioteca/obra/{slug}")
    page = response.text
    assert "x-robots-tag" not in response.headers
    assert "<script>alert(1)" not in page and "<img src=x" not in page and "Padrão" not in page
    data = json.loads(re.search(r'<script id="schema-json-ld"[^>]*>(.*?)</script>', page, re.S)[1])
    assert data["@type"] == "Book" and data["name"] == title and data["author"][0]["name"] == "Ana Fictícia"
    assert page.count("<h1>") == 1 and "Baixar PDF" in page and "em inglês" not in data["name"]
    assert f'rel="canonical" href="https://leitorum.com/biblioteca/obra/{slug}"' in page
    assert library.client.get(f"/biblioteca/obra/{slug}?x=1").headers["x-robots-tag"].startswith("noindex")


def test_old_address_redirects(library):
    work_id = library.add("Título Certo")
    response = library.client.get(f"/biblioteca/obra/{work_id}-titulo-errado", follow_redirects=False)
    assert (response.status_code, response.headers["location"]) == (301, f"/biblioteca/obra/{work_id}-titulo-certo")


@pytest.mark.parametrize("path", ["/biblioteca/obra/999-nada", "/biblioteca/obra/x", "/biblioteca/tema/nada",
                                  "/biblioteca/lugar/brasil", "/biblioteca/tema/<b>x", "/biblioteca/tema/genealogia"])
def test_missing_pages_are_404_and_noindex(library, path):
    response = library.client.get(path)
    assert response.status_code == 404 and "noindex" in response.headers["x-robots-tag"]
    assert "<b>x" not in response.text


def test_robots_and_sitemap(library):
    library.add("Mapa", ["categoria:genealogia-familia", "tema:genealogia"])
    robots = library.client.get("/robots.txt").text
    assert "Allow: /biblioteca" in robots and "/biblioteca/sitemap.xml" in robots
    sitemap = library.client.get("/biblioteca/sitemap.xml").text
    assert "/biblioteca/tema/genealogia" in sitemap and "/biblioteca/tema/xadrez" not in sitemap


# ---------------------------------------------------------------------------------------------- administração

def test_admin_routes_require_admin(library):
    paths = library.client.app.openapi()["paths"]
    checked = 0
    for path, methods in paths.items():
        if not path.startswith(ADM):
            continue
        for method in methods:
            url = re.sub(r"\{\w+\}", "1", path)
            assert library.client.request(method, url).status_code == 401, (method, path)
            assert library.client.request(method, url, headers=READER).status_code == 403, (method, path)
            checked += 1
    assert checked >= 14


def test_admin_publishes_a_book_end_to_end(library):
    c = library.client
    terms_by_slug = {(t["kind"], t["slug"]): t["id"] for t in c.get(f"{ADM}/termos", headers=ADMIN).json()}
    body = {**WORK, "term_ids": [terms_by_slug["categoria", "poesia"], terms_by_slug["tema", "amor"]]}
    work = c.post(f"{ADM}/obras", headers=ADMIN, json=body).json()
    assert work["status"] == "rascunho" and work["rights"]["status"] == "livre"
    early = c.post(f"{ADM}/obras/{work['id']}/publicar", headers=ADMIN, json={})
    assert early.status_code == 422 and early.json()["detail"]["reasons"]
    send = lambda data: c.post(f"{ADM}/obras/{work['id']}/arquivo", headers=ADMIN,  # noqa: E731
                               files={"arquivo": ("../../fora.pdf", data, "application/pdf")})
    assert send(b"nada").status_code == 422
    first, second = make_pdf(2, "um"), make_pdf(3, "dois")
    assert send(first).json()["file"]["pages"] == 2
    assert send(first).status_code == 409
    assert send(second).json()["file"]["pages"] == 3
    assert len(list((library.folder / "arquivos").rglob("*.pdf"))) == 1
    assert c.post(f"{ADM}/obras/{work['id']}/publicar", headers=ADMIN, json={}).json()["status"] == "publicada"
    assert [w["title"] for w in c.get(f"{API}/obras?q=ana&tema=amor").json()["items"]] == ["Livro Novo"]
    events = [e["event_type"] for e in c.get("/api/admin/audit-logs?limit=50", headers=ADMIN).json()["items"]]
    assert "biblioteca_obra_publicada" in events and "biblioteca_arquivo_enviado" in events


def test_admin_doubtful_rights_need_justification(library):
    c, work_id = library.client, library.add("Dúvida", death=1990, publish_it=False)
    refused = c.post(f"{ADM}/obras/{work_id}/publicar", headers=ADMIN, json={"justification": "ok"})
    assert refused.status_code == 422 and "1990" in " ".join(refused.json()["detail"]["reasons"])
    assert c.get(f"{ADM}/obras?estado=conferencia", headers=ADMIN).json()["total"] == 1
    done = c.post(f"{ADM}/obras/{work_id}/publicar", headers=ADMIN,
                  json={"justification": "Autorização fictícia por escrito dos herdeiros."}).json()
    assert done["status"] == "publicada" and done["rights_reviewed_by"]
    assert c.get(f"{API}/obras/{work_id}").json()["rights"] == {
        "basis": "conferencia_manual", "license_code": "", "license_url": "", "reviewed": True}


def test_removal_request_flow_and_contact_retention(library):
    c, work_id = library.client, library.add("Contestado")
    body = {"work_id": work_id, "reason": "direitos", "message": "Pedido fictício.", "contact": "contato@exemplo.test"}
    assert [c.post(f"{API}/pedidos-de-remocao", json=body).status_code for _ in range(6)] == [201] * 5 + [429]
    item = c.get(f"{ADM}/pedidos", headers=ADMIN).json()[0]
    closed = c.post(f"{ADM}/pedidos/{item['id']}/encerrar", headers=ADMIN,
                    json={"outcome": "retirado", "note": "Procede."}).json()
    assert closed["work_status"] == "retirada" and c.get(f"{API}/obras/{work_id}").status_code == 404
    again = c.post(f"{ADM}/pedidos/{item['id']}/encerrar", headers=ADMIN, json={"outcome": "recusado", "note": "abc"})
    assert again.status_code == 409
    with library.session() as s:
        s.get(RemovalRequest, item["id"]).closed_at = utc_now() - timedelta(days=91)
        s.commit()
        assert catalog.purge_contacts(s) == 1
        s.commit()
        contacts = list(s.scalars(select(RemovalRequest.contact).order_by(RemovalRequest.contact)))
        assert contacts == [""] + ["contato@exemplo.test"] * 4


def test_admin_terms(library):
    c = library.client
    made = c.post(f"{ADM}/termos", headers=ADMIN, json={
        "kind": "tema", "names": {"pt": "Relojoaria"}, "synonyms": {"en": ["watchmaking"]}})
    assert made.status_code == 201 and made.json()["slug"] == "relojoaria"
    again = c.post(f"{ADM}/termos", headers=ADMIN, json={"kind": "tema", "names": {"pt": "WATCHMAKING"}})
    assert again.status_code == 422 and "Já existe" in again.json()["detail"]["message"]
    items = {t["slug"]: t for t in c.get(f"{ADM}/termos", headers=ADMIN).json() if t["kind"] == "tema"}
    merged = c.post(f"{ADM}/termos/{made.json()['id']}/juntar", headers=ADMIN,
                    json={"target_id": items["invencoes"]["id"]}).json()
    assert merged["slug"] == "invencoes" and "watchmaking" in merged["synonyms"]["en"]
    edited = c.put(f"{ADM}/termos/{items['xadrez']['id']}", headers=ADMIN,
                   json={"names": {"pt": "Jogo de xadrez"}, "synonyms": {}, "is_active": False}).json()
    assert edited["label"] == "Jogo de xadrez" and edited["is_active"] is False


def test_file_list_is_admin_only_csv(library):
    library.add("Listado")
    text = library.client.get(f"{ADM}/lista-de-arquivos.csv", headers=ADMIN).text
    assert "Listado" in text and "sha256" in text
