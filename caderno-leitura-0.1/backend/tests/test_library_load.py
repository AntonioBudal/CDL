"""SC-001: 20 mil obras fictícias; busca com 3 filtros e todas as contagens em até 500 ms (percentil 95)."""
from __future__ import annotations

import random
import time

from sqlalchemy import insert, select, text

from app.db.types import utc_now
from app.library import search
from app.library.models import Contribution, Person, Term, Work, WorkTerm
from app.library.terms import ancestors
from tests.library_support import library, library_template  # noqa: F401

WORKS = 20_000


def fill(session) -> dict[str, list[str]]:
    rng = random.Random(130)
    kinds = {k: list(session.scalars(select(Term).where(Term.kind == k))) for k in search.TERM_FACETS}
    parents = {t.id: [a.id for a in ancestors(session, t)] for items in kinds.values() for t in items}
    words = [f"palavra{n}" for n in range(3000)]
    session.execute(insert(Person), [
        {"id": n, "name": f"Autor Fictício {n}", "normalized_name": f"autor ficticio {n}"} for n in range(1, 6001)])
    now = utc_now()
    works, people, links, index = [], [], {}, []
    for n in range(1, WORKS + 1):
        title = " ".join(rng.sample(words, 4))
        works.append({"id": n, "title": title, "slug": f"livro-{n}", "status": "publicada", "published_at": now,
                      "language": rng.choice(["pt", "en", "en", "en", "es", "fr", "de"])})
        author = min(6000, int(rng.paretovariate(0.6)))
        people.append({"work_id": n, "person_id": author, "role": "autor", "position": 0})
        for kind, amount in (("categoria", 1), ("tema", 3), ("epoca", 1), ("lugar", 1), ("genero", 1)):
            for term in rng.sample(kinds[kind], amount):
                links[n, term.id] = (kind, True)
                for parent in parents[term.id]:
                    links.setdefault((n, parent), (kind, False))
        index.append({"i": n, "t": title, "p": f"autor ficticio {author}", "x": "genealogia familia historia"})
    session.execute(insert(Work), works)
    session.execute(insert(Contribution), people)
    session.execute(insert(WorkTerm), [
        {"work_id": w, "term_id": t, "kind": k, "is_direct": d} for (w, t), (k, d) in links.items()])
    session.execute(text("INSERT INTO work_search(rowid, title, people, terms, extra) VALUES (:i, :t, :p, :x, '')"), index)
    session.commit()
    return {k: [t.slug for t in v] for k, v in kinds.items()}


def test_search_with_20_thousand_works(library):
    rng = random.Random(1)
    with library.session() as session:
        slugs = fill(session)
        times = []
        for n in range(40):
            filters = search.Filters(
                q="autor" if n % 4 == 0 else "", lingua=("en",), categoria=(rng.choice(["historia", "literatura"]),),
                lugar=("europa",) if n % 2 else (), tema=(rng.choice(slugs["tema"]),) if n % 2 == 0 else (),
            )
            start = time.perf_counter()
            result = search.search(session, filters)
            times.append(time.perf_counter() - start)
            assert result.total and result.facets["autor"]
        times.sort()
        p95 = times[int(len(times) * 0.95) - 1]
        everything = time.perf_counter()
        assert search.search(session, search.Filters()).total == WORKS
        everything = time.perf_counter() - everything
    started = time.perf_counter()
    assert library.client.get("/api/biblioteca/inicio").status_code == 200
    home = time.perf_counter() - started
    print(f"p95={p95 * 1000:.0f} ms, max={times[-1] * 1000:.0f}, sem filtro={everything * 1000:.0f}, início={home * 1000:.0f}")
    assert p95 <= 0.5, f"p95 de {p95 * 1000:.0f} ms"
