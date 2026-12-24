"""Spec 137: levar um livro da biblioteca para os estudos de quem está logado."""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from app.library import catalog
from app.library.catalog import PersonInput
from app.services import library_to_study
from app.services.canonical_categories import CANONICAL_INDEX_BY_SLUG
from app.services.media_quota import QuotaExceeded
from tests.library_support import ADMIN, READER, library, library_template  # noqa: F401

URL = "/api/books/from-library"


def take(library, work_id, who=READER):
    return library.client.post(f"{URL}/{work_id}", headers=who)


def books(library, who=READER):
    return library.client.get("/api/books", headers=who).json()


def test_every_library_area_has_a_decision():
    """SC-001: área nova no vocabulário obriga a decidir a categoria."""
    data = json.loads((Path(catalog.__file__).parents[1] / "data" / "library_terms.json").read_text(encoding="utf-8"))
    terms = data if isinstance(data, list) else data["terms"]
    assert set(library_to_study.STUDY_CATEGORIES) == {t["id"] for t in terms if t["kind"] == "categoria"}
    assert {s for v in library_to_study.STUDY_CATEGORIES.values() for s in v} <= set(CANONICAL_INDEX_BY_SLUG)


def test_book_arrives_with_the_catalog_data_and_cover(library):
    work = library.add("Peça de Teste", ["categoria:teatro", "tema:genealogia"], subtitle="Em três atos", year=1843,
                       people=[PersonInput("Ana Fictícia", "autor", death_year=1900),
                               PersonInput("Beto Fictício", "tradutor", death_year=1901)])
    assert library.client.get(f"{URL}/{work}", headers=READER).json() == {"book_id": None}
    response = take(library, work)
    assert response.status_code == 200
    assert response.json()["created"] and response.json()["cover_copied"]
    [book] = books(library)
    assert (book["title"], book["subtitle"], book["author"], book["year"]) == ("Peça de Teste", "Em três atos", "Ana Fictícia", 1843)
    assert [c["id"] for c in book["categories"]] == ["teatro"]
    assert (book["visibility"], book["reading_state"]) == ("private", None)
    cover = library.client.get(f"/api/covers/{book['cover_image']}", headers=READER)
    assert cover.status_code == 200 and cover.headers["content-type"] == "image/webp"
    assert library.client.get(f"{URL}/{work}", headers=READER).json() == {"book_id": book["id"]}


def test_unknown_or_ancient_year_and_area_without_match_stay_empty(library):
    first = library.add("Sem Ano", ["categoria:culinaria"])
    second = library.add("Muito Antigo", ["categoria:filosofia"], year=-380)
    take(library, first), take(library, second)
    found = {b["title"]: b for b in books(library)}
    assert found["Sem Ano"]["year"] is None and found["Sem Ano"]["categories"] == []
    assert found["Muito Antigo"]["year"] is None


@pytest.mark.parametrize(("title", "author", "mine", "my_author", "same"), [
    ("Memórias de Teste", "Ana Fictícia", "memorias de teste", "Fictícia, Ana", True),
    ("Memórias de Teste", "Ana Fictícia", "Memórias de Teste", None, True),
    ("Memórias de Teste", "Ana Fictícia", "Memórias de Teste", "Outra Pessoa", False),
    ("1001 тестовая задача", "Иван Тестов", "1001 noites de teste", "Иван Тестов", False),
    ("测试诗集", "测试人", "测试诗集", "测试人", True),
    ("测试诗集", "测试人", "另一本书", "测试人", False),
])
def test_same_title_and_author_open_the_existing_book(library, title, author, mine, my_author, same):
    work = library.add(title, author=author, language="zh" if title[0] == "测" else "pt")
    mine_id = library.client.post("/api/books", headers=READER, json={"title": mine, "author": my_author}).json()["id"]
    answer = take(library, work).json()
    assert (answer["book_id"] == mine_id, answer["created"]) == (same, not same)
    assert len(books(library)) == (1 if same else 2)


def test_two_authors_are_recognized_by_the_first(library):
    work = library.add("Livro a Dois", people=[PersonInput("Ana Fictícia", "autor", death_year=1900),
                                               PersonInput("Beto Inventado", "autor", death_year=1901)])
    mine = library.client.post("/api/books", headers=READER, json={"title": "Livro a dois", "author": "Fictícia, Ana"}).json()["id"]
    assert take(library, work).json()["book_id"] == mine
    other = library.add("Outro a Dois", people=[PersonInput("Ana Fictícia", "autor", death_year=1900),
                                                PersonInput("Beto Inventado", "autor", death_year=1901)])
    take(library, other)
    assert {b["title"]: b["author"] for b in books(library)}["Outro a Dois"] == "Ana Fictícia; Beto Inventado"


def test_trashed_book_does_not_count_and_people_do_not_mix(library):
    work = library.add("Livro de Teste")
    first = take(library, work).json()["book_id"]
    assert library.client.get(f"{URL}/{work}", headers=ADMIN).json() == {"book_id": None}
    other = take(library, work, ADMIN).json()
    assert other["created"] and other["book_id"] != first
    assert library.client.get(f"/api/books/{other['book_id']}", headers=READER).status_code == 404
    library.client.post(f"/api/books/{first}/trash", headers=READER)
    again = take(library, work).json()
    assert again["created"] and again["book_id"] != first


def test_needs_account_and_a_published_book(library, monkeypatch):
    work, draft = library.add("Livro de Teste"), library.add("Rascunho de Teste", publish_it=False)
    for method in ("get", "post"):
        call = getattr(library.client, method)
        assert call(f"{URL}/{work}").status_code == 401
        assert call(f"{URL}/{draft}", headers=READER).status_code == 404
        assert call(f"{URL}/99999", headers=READER).status_code == 404
    monkeypatch.setenv("LEITORUM_LIBRARY", "off")
    assert take(library, work).status_code == 404
    assert books(library) == []


def test_without_room_for_the_cover_the_book_still_arrives(library, monkeypatch):
    def full(*args, **kwargs):
        raise QuotaExceeded("user_quota", "cheio", {})

    monkeypatch.setattr(library_to_study, "process_and_save_cover", full)
    answer = take(library, library.add("Livro de Teste")).json()
    assert answer["created"] and not answer["cover_copied"]
    assert books(library)[0]["cover_image"] is None


def test_two_clicks_create_one_book(library):
    work = library.add("Livro de Teste")
    with ThreadPoolExecutor(4) as pool:
        answers = [r.json() for r in pool.map(lambda _: take(library, work), range(4))]
    assert len({a["book_id"] for a in answers}) == 1 and sum(a["created"] for a in answers) == 1
    assert len(books(library)) == 1
