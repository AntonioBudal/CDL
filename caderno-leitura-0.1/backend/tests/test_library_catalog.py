"""Spec 130: catálogo, arquivos, termos, busca, filtros, migração e cópia."""
from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime, timedelta

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import func, select

from app.library import backup, catalog, db as library_db, search, terms
from app.library.catalog import CatalogError, PersonInput, WorkInput
from app.library.config import get_catalog_path, validate_library_settings
from app.library.models import LibraryBase, LibraryFile, Term, Work, WorkTerm
from app.library.pdf_check import InvalidPdf, check_pdf
from app.library.storage import LibraryStorageError, get_store, receive
from tests.library_support import library, library_template, make_pdf  # noqa: F401


def titles(result):
    return {w.title for w in result.works}


# ---------------------------------------------------------------------------------------------- banco

def test_migration_matches_models_and_downgrades(library):
    with library_db.get_library_engine().connect() as connection:
        context = MigrationContext.configure(connection, opts={
            "include_object": lambda o, name, kind, *_: not (kind == "table" and name.startswith("work_search"))})
        assert compare_metadata(context, LibraryBase.metadata) == []
        assert connection.exec_driver_sql("PRAGMA journal_mode").scalar() == "wal"
    library_db.get_library_engine().dispose()
    command.downgrade(library_db.alembic_config(get_catalog_path()), "base")
    with sqlite3.connect(get_catalog_path()) as c:
        assert {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")} == {"alembic_version"}


def test_lost_catalog_is_never_recreated_empty(library):
    library.add()
    library_db.get_library_engine().dispose()
    library_db.reset_library_engines()
    for suffix in ("", "-wal", "-shm"):
        (library.folder / f"catalogo.db{suffix}").unlink(missing_ok=True)
    with pytest.raises(library_db.LibraryUnavailable):
        library_db.ensure_catalog()
    assert library.client.get("/api/biblioteca/inicio").status_code == 503
    assert not (library.folder / "catalogo.db").exists()


def test_missing_disk_marker_keeps_library_unavailable(library, monkeypatch, tmp_path):
    monkeypatch.delenv("LEITORUM_LIBRARY_DIR")
    monkeypatch.delenv("CADERNO_DATABASE_PATH")
    root = tmp_path / "hd-errado"
    root.mkdir()
    monkeypatch.setenv("LEITORUM_STORAGE_ROOT", str(root))
    assert library.client.get("/api/biblioteca/estado").json() == {"enabled": True, "available": False}
    assert list(root.iterdir()) == []
    monkeypatch.setenv("LEITORUM_LIBRARY_DIR", str(library.folder))


@pytest.mark.parametrize(("name", "value"), [
    ("LEITORUM_LIBRARY", "talvez"), ("LEITORUM_LIBRARY_MAX_BYTES", "muito"), ("LEITORUM_LIBRARY_HOURLY_BOOKS", "0")])
def test_invalid_settings_are_refused(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValueError, match=name):
        validate_library_settings()


# ---------------------------------------------------------------------------------------------- arquivos

@pytest.mark.parametrize("content", [b"", b"texto comum", b"%PDF-1.7\nlixo", b"PK\x03\x04"])
def test_invalid_pdf_is_refused(tmp_path, content):
    path = tmp_path / "x.pdf"
    path.write_bytes(content)
    with pytest.raises(InvalidPdf):
        check_pdf(path)


def test_encrypted_and_active_pdf(tmp_path):
    path = tmp_path / "x.pdf"
    path.write_bytes(make_pdf(password="segredo-de-teste"))
    with pytest.raises(InvalidPdf, match="senha"):
        check_pdf(path)
    path.write_bytes(make_pdf(4, javascript=True))
    info = check_pdf(path)
    assert info.pages == 4 and "JavaScript" in info.warnings[0]


def test_file_limits_leave_nothing_behind(library, monkeypatch):
    for name, message in (("LEITORUM_LIBRARY_MAX_FILE_BYTES", "limite"), ("LEITORUM_LIBRARY_MAX_BYTES", "espaço")):
        with monkeypatch.context() as m, library.session() as s:
            m.setenv(name, "10")
            with pytest.raises(LibraryStorageError, match=message):
                with receive(s, [b"x" * 8, b"x" * 8]):
                    pass
    assert list((library.folder / "recebidos").iterdir()) == []


def test_same_file_is_not_stored_twice(library):
    pdf = make_pdf(seed="igual")
    library.add("Um", pdf=pdf)
    with pytest.raises(catalog.DuplicateFile, match="Um"):
        library.add("Dois", pdf=pdf)
    assert len(list((library.folder / "arquivos").rglob("*.pdf"))) == 1


def test_store_refuses_paths_outside_folder(library):
    for bad in ("../../x", "a" * 63, "A" * 64):
        with pytest.raises(ValueError):
            get_store().path_for(bad, "pdf")


# ---------------------------------------------------------------------------------------------- publicação

def test_publish_requires_file_category_and_rights(library):
    with library.session() as s:
        work = catalog.create_work(s, WorkInput(title="Sem nada", language="pt"))
        with pytest.raises(CatalogError) as error:
            catalog.publish(s, work)
        assert len(error.value.reasons) == 2
    with pytest.raises(CatalogError, match="conferência"):
        library.add("Protegido", death=1990)
    work_id = library.add("Protegido", death=1990, publish_it=False)
    with library.session() as s:
        work = catalog.get_work(s, work_id)
        with pytest.raises(CatalogError):
            catalog.publish(s, work, reviewer="dono", justification="curta")
        assert work.status == "conferencia"
        done = catalog.publish(s, work, reviewer="dono", justification="Autorização escrita da família, fictícia.")
        assert (done.status, done.rights_basis, done.rights_reviewed_by) == ("publicada", "conferencia_manual", "dono")


def test_reserved_rights_never_publish(library):
    with pytest.raises(CatalogError, match="não pode"):
        library.add("Reservado", license_code="reservados")


def test_editing_people_can_send_back_to_review(library):
    work_id = library.add("Mudou")
    with library.session() as s:
        work = catalog.update_work(s, catalog.get_work(s, work_id), WorkInput(
            title="Mudou", language="pt", people=[PersonInput("Ana Fictícia", "autor", death_year=1999)],
            term_ids=[library.term(s, "categoria", "romance")]))
        assert work.status == "conferencia" and "1999" in work.status_reason
        assert search.search(s, search.Filters(q="mudou")).total == 0


def test_active_pdf_needs_review(library):
    with pytest.raises(CatalogError, match="conferência"):
        library.add("Ativo", pdf=make_pdf(javascript=True))


def test_people_with_different_years_stay_separate(library):
    library.add("A", author="João Silva", death=1900)
    library.add("B", author="João Silva", death=1910)
    library.add("C", author="joao silva", death=1900)
    with library.session() as s:
        assert s.scalar(select(func.count()).select_from(catalog.Person)) == 2


# ---------------------------------------------------------------------------------------------- termos

def test_seed_is_consistent_and_never_undoes_edits(library, tmp_path):
    with library.session() as s:
        total = s.scalar(select(func.count()).select_from(Term))
        entries = json.loads(terms.SEED_FILE.read_text(encoding="utf-8"))
        assert total == len(entries)
        for term in s.scalars(select(Term)):
            assert len(terms.ancestors(s, term)) < terms.MAX_DEPTH.get(term.kind, 1)
        for entry in entries:
            for kind, slugs in entry.get("shortcut", {}).items():
                assert kind == "lingua" or all(terms.find_term(s, kind, x) for x in slugs), entry["id"]
        genealogy = terms.find_term(s, "tema", "genealogia")
        terms.update_term(s, genealogy, names={"pt": "Genealogias"}, synonyms={}, is_active=False)
        s.commit()
        assert terms.sync_seed(s) == 0
        s.refresh(genealogy)
        assert terms.preferred_label(genealogy) == "Genealogias" and not genealogy.is_active


@pytest.mark.parametrize("query", ["árvore genealógica", "arvore genealogica", "GENEALOGY", "genealogia", "Linhagens"])
def test_synonyms_in_any_language_reach_the_theme(library, query):
    library.add("Famílias do Porto", ["categoria:genealogia-familia", "tema:genealogia", "lugar:porto"])
    library.add("Outro livro")
    with library.session() as s:
        assert [t.slug for t, _ in search.suggest_terms(s, query)][0] in ("genealogia", "genealogia-familia")
        assert "genealogia" in [t.slug for t, _ in search.suggest_terms(s, query)]
        assert titles(search.search(s, search.Filters(q=query))) == {"Famílias do Porto"}


def test_duplicate_theme_is_refused_even_by_synonym(library):
    with library.session() as s:
        for name in ("GENEALOGIA", "Arvore Genealogica"):
            with pytest.raises(terms.TermError, match="Já existe"):
                terms.create_term(s, kind="tema", names={"pt": name})


def test_merge_moves_books_synonyms_and_address(library):
    work_id = library.add("Brasões", ["categoria:genealogia-familia", "tema:heraldica"])
    with library.session() as s:
        old, new = terms.find_term(s, "tema", "heraldica"), terms.find_term(s, "tema", "genealogia")
        for changed in terms.merge_terms(s, old, new):
            search.index_work(s, changed)
        s.commit()
        assert titles(search.search(s, search.Filters(tema=("genealogia",)))) == {"Brasões"}
        assert titles(search.search(s, search.Filters(q="brasão de armas"))) == {"Brasões"}
        assert terms.resolve(s, terms.find_term(s, "tema", "heraldica")).slug == "genealogia"
        assert terms.sync_seed(s) == 0
        assert work_id
    response = library.client.get("/biblioteca/tema/heraldica", follow_redirects=False)
    assert (response.status_code, response.headers["location"]) == (301, "/biblioteca/tema/genealogia")


def test_tree_rules(library):
    with library.session() as s:
        area, category = terms.find_term(s, "categoria", "historia"), terms.find_term(s, "categoria", "arqueologia")
        with pytest.raises(terms.TermError, match="nível máximo"):
            terms.create_term(s, kind="categoria", names={"pt": "Fundo demais"}, parent_id=category.id)
        with pytest.raises(terms.TermError):
            terms.update_term(s, area, parent_id=category.id)
        with pytest.raises(terms.TermError, match="pai"):
            terms.create_term(s, kind="tema", names={"pt": "Com pai"}, parent_id=area.id)


def test_moving_a_place_updates_ancestors(library):
    library.add("Livro do Porto", ["categoria:romance", "lugar:porto"])
    with library.session() as s:
        porto = terms.find_term(s, "lugar", "porto")
        terms.update_term(s, porto, parent_id=terms.find_term(s, "lugar", "espanha").id)
        assert search.search(s, search.Filters(lugar=("portugal",))).total == 0
        assert search.search(s, search.Filters(lugar=("espanha",))).total == 1


# ---------------------------------------------------------------------------------------------- filtros

@pytest.fixture
def shelf(library):
    library.add("G1", ["categoria:genealogia-familia", "tema:genealogia", "tema:heraldica", "lugar:lisboa",
                       "epoca:seculo-xix"], author="Ana Um")
    library.add("G2", ["categoria:genealogia-familia", "tema:genealogia", "lugar:espanha"], language="es", author="Ana Dois")
    library.add("H1", ["categoria:historia-local", "tema:heraldica", "lugar:portugal"], language="en", author="Ana Um")
    library.add("R1", ["categoria:romance"], author="Ana Três")
    return library


@pytest.mark.parametrize(("filters", "expected"), [
    ({"tema": ("genealogia",)}, {"G1", "G2"}),
    ({"tema": ("genealogia", "heraldica")}, {"G1"}),                     # temas restringem
    ({"lingua": ("pt", "es")}, {"G1", "G2", "R1"}),                      # o resto amplia
    ({"lugar": ("portugal",)}, {"G1", "H1"}),                            # pai inclui filhos
    ({"lugar": ("portugal", "espanha"), "tema": ("genealogia",)}, {"G1", "G2"}),
    ({"categoria": ("historia",)}, {"G1", "G2", "H1"}),
    ({"epoca": ("idade-contemporanea",)}, {"G1"}),
    ({"q": "ana um"}, {"G1", "H1"}), ({"q": "!!!"}, set()), ({"tema": ("nao-existe",)}, set()),
])
def test_filter_combinations(shelf, filters, expected):
    with shelf.session() as s:
        assert titles(search.search(s, search.Filters(**filters))) == expected


def test_facet_counts_match_what_a_click_returns(shelf):
    """Toda contagem mostrada é igual ao resultado de marcar a opção; nada leva a lista vazia."""
    with shelf.session() as s:
        for base in ({}, {"tema": ("genealogia",)}, {"lingua": ("pt",)}, {"lugar": ("portugal",), "q": "ana"}):
            facets = search.search(s, search.Filters(**base)).facets
            for name, options in facets.items():
                for option in options:
                    assert option.count > 0
                    value = int(option.value) if name == "autor" else option.value
                    chosen = (*base.get(name, ()), value) if name == "tema" else (value,)
                    found = search.search(s, search.Filters(**{**base, name: tuple(dict.fromkeys(chosen))}))
                    assert found.total == option.count, (base, name, option)


@pytest.mark.parametrize("query", ['" OR 1', "title:x", "a* NEAR b", "x' --", "(", "AND", "😀", "a" * 200, "- -"])
def test_search_syntax_is_never_interpreted(shelf, query):
    with shelf.session() as s:
        search.search(s, search.Filters(q=query))
        search.suggest_terms(s, query)


def test_similar_and_editions(shelf):
    a = shelf.add("Obra", ["categoria:genealogia-familia", "tema:genealogia"], group_key="obra ficticia")
    b = shelf.add("Work", ["categoria:genealogia-familia", "tema:genealogia"], language="en", group_key="Obra Fictícia")
    with shelf.session() as s:
        work = catalog.get_work(s, a)
        assert [w.id for w in catalog.editions(s, work)] == [b]
        similar = [w.title for w in catalog.similar(s, work)]
        assert set(similar) == {"G1", "G2"} and "R1" not in similar


def test_search_finds_collected_book_by_portuguese_title(shelf, monkeypatch):
    monkeypatch.setattr(search, "portuguese_titles", lambda: {("gutenberg", "77"): ("O Título Fictício", "Outro Nome")})
    same_code = shelf.add("Obra Manual")
    collected = shelf.add("Fictional Title", language="en")
    with shelf.session() as s:
        s.get(Work, collected).source, s.get(Work, collected).source_id = "gutenberg", "77"
        s.get(Work, same_code).source_id = "77"  # mesmo código em outra fonte não recebe o título
        search.reindex_all(s)
        s.commit()
        for query in ("titulo ficticio", "Outro nome", "fictional"):
            assert titles(search.search(s, search.Filters(q=query))) == {"Fictional Title"}
        assert s.get(Work, collected).title == "Fictional Title"


def test_portuguese_titles_file():
    table = search.portuguese_titles()
    assert "Dom Quixote" in table[("gutenberg", "2000")]
    assert "Guerra e Paz" in table[("gutenberg", "2600")]
    assert "Frei Luís de Sousa" in table[("gutenberg", "17591")]
    assert all(code.isdigit() and names and all(n.strip() for n in names) for (_, code), names in table.items())


def test_reindex_all_rebuilds_the_same_index(shelf):
    with shelf.session() as s:
        before = titles(search.search(s, search.Filters(q="genealogia")))
        assert search.reindex_all(s) == 4
        assert titles(search.search(s, search.Filters(q="genealogia"))) == before


# ---------------------------------------------------------------------------------------------- cópia

def test_weekly_backup_rotation_and_list(library, monkeypatch, tmp_path):
    library.add("=PERIGO()")
    folder = tmp_path / "copias"
    folder.mkdir()
    (folder / "caderno-auto-x.db").write_bytes(b"outro")
    monkeypatch.setattr(backup, "get_backup_dir", lambda: folder)
    monkeypatch.setattr(backup, "get_secondary_backup_dir", lambda: None)
    start = datetime(2026, 12, 23, tzinfo=UTC)
    made = [backup.run_weekly_backup_if_due(get_catalog_path(), start + timedelta(days=d)) for d in range(0, 77)]
    assert sum(m is not None for m in made) == 11
    assert len(list(folder.glob("biblioteca-semanal-*.db"))) == 8 and (folder / "caderno-auto-x.db").exists()
    with sqlite3.connect(sorted(folder.glob("biblioteca-semanal-*.db"))[-1]) as copy:
        assert copy.execute("SELECT count(*) FROM works").fetchone()[0] == 1
    with library.session() as s:
        text = backup.file_list_csv(s)
        assert "'=PERIGO()" in text and s.scalar(select(LibraryFile.sha256)) in text
        assert s.scalar(select(func.count()).select_from(WorkTerm)) == 2 and s.scalar(select(Work.id))
