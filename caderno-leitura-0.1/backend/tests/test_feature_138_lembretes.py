"""Spec 138: lembretes de anotação. Livros, pessoas e notas fictícios."""
from __future__ import annotations

import json
import sqlite3
import zipfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest
from alembic import command
from alembic.config import Config

from app.core.config import BACKEND_DIR
from app.library import reading
from app.library.models import Work
from tests.library_support import ADMIN, READER, library, library_template  # noqa: F401

PARAGRAPH = "<p>" + "Palavra fictícia de teste. " * 60 + "</p>"


def book(*pieces: tuple) -> reading.ReadingBook:
    """Cada peça: título, texto depois dele se o coletor o marcou e o nível (2)."""
    body, headings = "", []
    for number, (title, after, marked, *rest) in enumerate(pieces):
        level = rest[0] if rest else 2
        body += f'<h{level} id="t{number}"{" class=\"lt-capitulo\"" if marked else ""}>{title}</h{level}>{after}'
        headings.append((f"t{number}", level, title))
    return reading.build(body, "", headings, 7, "a" * 16, {})


def names(found: reading.ReadingBook) -> list[str]:
    return [c["title"] for c in found.chapters]


# ------------------------------------------------------------------------------------------------ capítulos do livro (FR-001)

def test_chapters_come_from_the_marks_and_include_the_opening():
    found = book(("Primeiro", PARAGRAPH, False), ("Segundo", PARAGRAPH, True), ("Uma parte dele", PARAGRAPH, False), ("Terceiro", PARAGRAPH, True))
    assert names(found) == ["Primeiro", "Segundo", "Terceiro"]
    assert [c["unit"] for c in found.chapters] == [0, 2, 6]
    assert [c["anchor"] for c in found.chapters] == ["t-t0", "t-t1", "t-t3"]


def test_followed_titles_are_one_name_and_a_title_page_is_not_a_chapter():
    found = book(("LIVRO DE TESTE", "<p>por Ana Fictícia</p>", False), ("CAPÍTULO I", "", True), ("O começo", PARAGRAPH, False),
                 ("CAPÍTULO II", "", True), ("O fim", PARAGRAPH, False))
    assert names(found) == ["CAPÍTULO I — O começo", "CAPÍTULO II — O fim"]


def test_book_without_marks_has_no_chapters():
    assert book(("Um", PARAGRAPH, False), ("Dois", PARAGRAPH, False)).chapters == []
    assert reading.build(PARAGRAPH, "", [], 7, "a" * 16, {}).chapters == []


def test_long_name_is_cut():
    [only] = book(("Nome " * 60, PARAGRAPH, True)).chapters
    assert len(only["title"]) <= reading.MAX_NAME


def test_a_mark_that_holds_the_whole_book_is_divided_by_its_own_titles():
    """O coletor às vezes marca a folha de rosto, o livro inteiro e a errata (T001)."""
    found = book(("ANA FICTÍCIA", "<p>Editora de Teste, segunda edição revista e aumentada</p>", True), ("LIVRO DE TESTE", "", True, 1),
                 ("I", PARAGRAPH, False, 3), ("II", PARAGRAPH, False, 3), ("Nota", "<p>" + "nota " * 40 + "</p>", False, 4), ("III", PARAGRAPH, False, 3),
                 ("Lista de erros", "<p>nenhum</p>", True))
    assert names(found) == ["ANA FICTÍCIA", "LIVRO DE TESTE — I", "II", "III", "Lista de erros"]


def test_repeated_names_say_which_part_they_belong_to():
    found = book(("PARTE UM", "", True), ("Capítulo I", PARAGRAPH, False), ("Capítulo II", PARAGRAPH, True), ("PARTE DOIS", "", True),
                 ("Capítulo I", PARAGRAPH, False), ("Capítulo II", PARAGRAPH, True), ("Capítulo II", PARAGRAPH, True))
    assert names(found) == ["PARTE UM — Capítulo I", "PARTE UM — Capítulo II", "PARTE DOIS — Capítulo I", "PARTE DOIS — Capítulo II",
                            "PARTE DOIS — Capítulo II (2)"]


# ------------------------------------------------------------------------------------------------ migração (FR-006, SC-006)

def test_migration_0044_up_and_down_keeps_the_rest(tmp_path):
    db = tmp_path / "migracao" / "caderno.db"
    db.parent.mkdir()
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.attributes["database_path"] = db

    def rows(table: str) -> tuple[list[str], list[tuple]]:
        with closing(sqlite3.connect(db)) as conn:
            columns = [r[1] for r in conn.execute(f"PRAGMA table_info({table})")]
            return columns, conn.execute(f"SELECT * FROM {table} ORDER BY id").fetchall()

    command.upgrade(cfg, "0043_user_locale")
    with closing(sqlite3.connect(db)) as conn:
        owner = conn.execute("SELECT id FROM users LIMIT 1").fetchone()[0]
        conn.execute("INSERT INTO books (id, user_id, title) VALUES (1, ?, 'Livro de Teste')", (owner,))
        conn.execute("INSERT INTO chapters (book_id, name, position) VALUES (1, 'Capítulo 1', 0), (1, 'Capítulo 2', 1)")
        conn.commit()
    before = rows("books"), rows("chapters")
    command.upgrade(cfg, "0044_library_links")
    for table, name, (columns, old) in (("books", "library_work_id", before[0]), ("chapters", "library_anchor", before[1])):
        now, new = rows(table)
        assert now == [*columns, name] and new == [(*row, None) for row in old]
    with closing(sqlite3.connect(db)) as conn:
        conn.execute("UPDATE chapters SET library_anchor = 't-a' WHERE position = 0")
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("UPDATE chapters SET library_anchor = 't-a' WHERE position = 1")
    command.check(cfg)
    command.downgrade(cfg, "0043_user_locale")
    assert (rows("books"), rows("chapters")) == before


# ------------------------------------------------------------------------------------------------ destino da anotação (FR-007, FR-008)

URL = "/api/books/from-library"


def add_text(library, work_id: int, titles: list[str], prefix: str = "c") -> None:
    """Livro com um capítulo marcado para cada título, na âncora ``t-c1``, ``t-c2``…"""
    body = "".join(f'<h2 id="{prefix}{i}" class="lt-capitulo">{t}</h2>{PARAGRAPH}' for i, t in enumerate(titles, 1))
    folder = library.folder / "html"
    folder.mkdir(exist_ok=True)
    with zipfile.ZipFile(folder / f"gutenberg-{work_id}.zip", "w") as archive:
        archive.writestr("limpo.json", json.dumps({"body": body, "css": "", "headings": [[f"{prefix}{i}", 2, t] for i, t in enumerate(titles, 1)]}))
    with library.session() as s:
        work = s.get(Work, work_id)
        work.source, work.source_id = "gutenberg", str(work_id)
        for file in work.files:
            file.is_generated = True
        s.commit()


def note(library, work_id, anchor, who=READER):
    return library.client.post(f"{URL}/{work_id}/chapters", headers=who, json={"anchor": anchor})


def chapters(library, book_id, who=READER) -> list[dict]:
    return library.client.get(f"/api/books/{book_id}/chapters", headers=who).json()


def titles(library, book_id) -> list[str]:
    return [c["name"] for c in chapters(library, book_id)]


@pytest.fixture
def work(library):  # noqa: F811
    work_id = library.add("Livro de Teste")
    add_text(library, work_id, ["Um", "Dois", "Três", "Quatro", "Cinco"])
    return work_id


def test_public_index_brings_the_chapters_without_opening_the_studies(library, work):  # noqa: F811
    index = library.client.get(f"/api/biblioteca/obras/{work}/texto").json()
    assert [(c["title"], c["anchor"]) for c in index["chapters"]] == [
        ("Um", "t-c1"), ("Dois", "t-c2"), ("Três", "t-c3"), ("Quatro", "t-c4"), ("Cinco", "t-c5")]
    assert not library.acervo_queries


def test_first_note_brings_book_and_chapter_and_the_next_ones_follow_the_book_order(library, work):  # noqa: F811
    first = note(library, work, "t-c5")
    assert first.status_code == 200, first.text
    book_id = first.json()["book_id"]
    book_data = library.client.get(f"/api/books/{book_id}", headers=READER).json()
    assert (book_data["title"], book_data["library_work_id"]) == ("Livro de Teste", work)
    assert note(library, work, "t-c5").json() == first.json()
    library.client.post(f"/api/books/{book_id}/chapters", headers=READER, json={"name": "Meu capítulo"})
    for anchor in ("t-c2", "t-c4", "t-c1"):
        assert note(library, work, anchor).json()["book_id"] == book_id
    assert titles(library, book_id) == ["Um", "Dois", "Quatro", "Cinco", "Meu capítulo"]
    assert [c["position"] for c in chapters(library, book_id)] == list(range(5))


def test_renamed_book_and_chapter_keep_receiving_the_notes(library, work):  # noqa: F811
    first = note(library, work, "t-c1").json()
    book_id, chapter_id = first["book_id"], first["chapter_id"]
    library.client.patch(f"/api/books/{book_id}", headers=READER, json={"title": "Outro nome", "author": "Outra Pessoa"})
    library.client.patch(f"/api/books/{book_id}/chapters/{chapter_id}", headers=READER, json={"name": "Outro capítulo"})
    assert note(library, work, "t-c1").json() == first
    assert library.client.post(f"{URL}/{work}", headers=READER).json()["book_id"] == book_id
    assert library.client.get(f"{URL}/{work}", headers=READER).json() == {"book_id": book_id}


def test_chapter_made_by_hand_is_used_unless_there_are_two(library, work):  # noqa: F811
    book_id = library.client.post("/api/books", headers=READER, json={"title": "livro de teste", "author": "Fictícia, Ana"}).json()["id"]
    make = lambda name: library.client.post(f"/api/books/{book_id}/chapters", headers=READER, json={"name": name}).json()["id"]  # noqa: E731
    mine = make("dois.")
    twins = {make("Três"), make("três")}
    assert note(library, work, "t-c2").json() == {"book_id": book_id, "chapter_id": mine}
    assert note(library, work, "t-c3").json()["chapter_id"] not in twins
    assert len(chapters(library, book_id)) == 4


def test_book_without_chapters_uses_a_single_one(library):  # noqa: F811
    plain = library.add("Sem Capítulos")
    first = note(library, plain, None).json()
    assert note(library, plain, None).json() == first
    [only] = chapters(library, first["book_id"])
    assert (only["name"], only["library_anchor"]) == ("Anotações de leitura", "livro")


def test_text_collected_again_with_other_anchors_finds_the_chapter_by_name(library, work):  # noqa: F811
    first = note(library, work, "t-c2").json()
    add_text(library, work, ["Prefácio de Teste", "Um", "Dois"], prefix="novo")
    assert note(library, work, "t-novo3").json() == first
    assert note(library, work, "t-c2").status_code == 422


def test_editions_with_the_same_title_and_author_stay_apart(library, work):  # noqa: F811
    other = library.add("Livro de Teste", pdf=None, language="en")
    first, second = note(library, work, None).json(), note(library, other, None).json()
    assert first["book_id"] != second["book_id"]
    assert library.client.get(f"{URL}/{other}", headers=READER).json() == {"book_id": second["book_id"]}


def test_trashed_book_and_deleted_chapter_do_not_receive_notes(library, work):  # noqa: F811
    first = note(library, work, "t-c1").json()
    library.client.delete(f"/api/books/{first['book_id']}/chapters/{first['chapter_id']}", headers=READER)
    second = note(library, work, "t-c1").json()
    assert second["book_id"] == first["book_id"] and len(chapters(library, first["book_id"])) == 1
    library.client.post(f"/api/books/{first['book_id']}/trash", headers=READER)
    assert note(library, work, "t-c1").json()["book_id"] != first["book_id"]


def test_refuses_who_or_what_should_not_pass(library, work):  # noqa: F811
    draft = library.add("Rascunho de Teste", publish_it=False)
    assert library.client.post(f"{URL}/{work}/chapters", json={"anchor": None}).status_code == 401
    assert note(library, draft, None).status_code == 404 and note(library, 99999, None).status_code == 404
    for wrong in ("t-c9", "livro", "", "x" * 300, 5):
        assert note(library, work, wrong).status_code == 422
    assert library.client.post(f"{URL}/{work}/chapters", headers=READER, json={"anchor": None, "name": "Nome"}).status_code == 422
    assert library.client.get("/api/books", headers=READER).json() == []


def test_people_never_reach_each_others_books_and_the_link_is_private(library, work):  # noqa: F811
    mine, other = note(library, work, "t-c1").json(), note(library, work, "t-c1", ADMIN).json()
    assert mine["book_id"] != other["book_id"]
    assert library.client.get(f"/api/books/{other['book_id']}/chapters", headers=READER).status_code == 404
    shared = library.client.put(f"/api/books/{other['book_id']}/visibility", headers=ADMIN, json={"visibility": "public"})
    assert shared.status_code == 200, shared.text
    assert library.client.get(f"/api/books/{other['book_id']}", headers=READER).json()["library_work_id"] is None
    assert [c["library_anchor"] for c in chapters(library, other["book_id"])] == [None]
    assert [c["library_anchor"] for c in chapters(library, other["book_id"], ADMIN)] == ["t-c1"]


def test_twenty_requests_at_once_create_one_book_and_one_chapter(library, work):  # noqa: F811
    """SC-005."""
    with ThreadPoolExecutor(8) as pool:
        answers = [r.json() for r in pool.map(lambda _: note(library, work, "t-c3"), range(20))]
    assert len({(a["book_id"], a["chapter_id"]) for a in answers}) == 1
    assert len(library.client.get("/api/books", headers=READER).json()) == 1
    assert titles(library, answers[0]["book_id"]) == ["Três"]
