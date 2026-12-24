"""Biblioteca pública (spec 130): busca, ficha, páginas para buscadores e entrega do PDF.

Nada aqui pede conta nem grava cookie (FR-018), e nenhuma rota abre o banco do acervo: só ``LibrarySession``.
"""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path as FilePath
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, Response, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_app_base_url
from app.core.rate_limiter import InMemoryRateLimiter, get_client_ip
from app.library import catalog, pages, reading, search, terms
from app.library.config import is_library_enabled
from app.library.covers.store import cover_data, cover_file, cover_key, cover_url
from app.library.db import LibrarySession, LibraryUnavailable, PageSession, get_library_engine
from app.library.delivery import limiter, pdf_response
from app.library.models import LibraryFile, RemovalRequest, Term, Work
from app.library.storage import get_store
from app.schemas.common import SQLITE_MAX_INTEGER
from app.schemas.library import (
    CategoryOut,
    FacetOptionOut,
    FileOut,
    HomeOut,
    LibraryState,
    PersonOut,
    RemovalRequestIn,
    ReadingIndexOut,
    ReadingPartOut,
    RightsOut,
    ShortcutOut,
    SuggestionOut,
    TermOut,
    TermRef,
    WorkCard,
    WorkListOut,
    WorkOut,
)

api_router = APIRouter(prefix="/biblioteca", tags=["Biblioteca pública"])
page_router = APIRouter(prefix="/biblioteca", include_in_schema=False)
PositiveId = Annotated[int, Path(gt=0, le=SQLITE_MAX_INTEGER)]
request_limiter = InMemoryRateLimiter(max_attempts=5, window_seconds=3600)
search_limiter = InMemoryRateLimiter(max_attempts=240, window_seconds=60)
logger = logging.getLogger(__name__)
NOT_FOUND = "Não encontrado na biblioteca."
MAX_PAGE = 2000
SITEMAP_LIMIT = 45_000


def limit_searches(request: Request) -> None:
    allowed, retry = search_limiter.check_rate_limit(get_client_ip(request))
    if not allowed:
        raise HTTPException(429, detail="Muitas buscas seguidas. Aguarde um instante.",
                            headers={"Retry-After": str(retry)})


# ------------------------------------------------------------------------------------------------ conversões

def work_card(work: Work) -> WorkCard:
    people = catalog.people_by_role(work, "autor") or catalog.people_by_role(work, "organizador")
    return WorkCard(
        id=work.id, slug=catalog.public_slug(work), title=work.title, subtitle=work.subtitle,
        authors=[p.name for p in people], language=work.language, year=work.year,
        pages=next((f.pages for f in work.files if f.pages), None),
        cover=cover_url(work),
    )


def file_out(work: Work) -> FileOut | None:
    """``None`` quando não há PDF ou ele sumiu do disco: a tela não mostra botões que não funcionam."""
    for file in work.files:
        if get_store().path_for(file.sha256, file.format) is not None:
            return FileOut(url=pages.file_url(work, file.id), size=file.size, pages=file.pages,
                           is_generated=file.is_generated)
    return None


def _ref(term: Term) -> dict:
    return {"kind": term.kind, "slug": term.slug, "label": terms.preferred_label(term)}


def _suggestions(session: Session, items: list[Term], counts: dict[int, int] | None = None) -> list[SuggestionOut]:
    if counts is None:
        counts = search.published_counts(session, [t.id for t in items])
    found = [SuggestionOut(**_ref(t), count=counts[t.id]) for t in items if counts.get(t.id)]
    return sorted(found, key=lambda s: (-s.count, s.label))


def _split(value: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(v for v in (x.strip().lower() for x in value.split(",")) if v))[:20]


def read_filters(
    q: Annotated[str, Query(max_length=200)] = "",
    categoria: Annotated[str, Query(max_length=600)] = "",
    tema: Annotated[str, Query(max_length=600)] = "",
    epoca: Annotated[str, Query(max_length=600)] = "",
    lugar: Annotated[str, Query(max_length=600)] = "",
    genero: Annotated[str, Query(max_length=600)] = "",
    lingua: Annotated[str, Query(max_length=200)] = "",
    autor: Annotated[str, Query(max_length=200)] = "",
) -> search.Filters:
    authors = tuple(int(x) for x in _split(autor) if re.fullmatch(r"\d{1,18}", x))
    return search.Filters(q=q.strip(), categoria=_split(categoria), tema=_split(tema), epoca=_split(epoca),
                          lugar=_split(lugar), genero=_split(genero), lingua=_split(lingua), autor=authors)


def _selected(session: Session, filters: search.Filters) -> dict[str, list[FacetOptionOut]]:
    """Nome de cada filtro marcado, mesmo quando a opção já não aparece nas contagens."""
    result: dict[str, list[FacetOptionOut]] = {}
    for kind in search.TERM_FACETS:
        for slug in getattr(filters, kind):
            term = terms.find_term(session, kind, slug)
            label = terms.preferred_label(term) if term else slug
            result.setdefault(kind, []).append(FacetOptionOut(value=slug, label=label, count=0))
    for lang in filters.lingua:
        result.setdefault("lingua", []).append(FacetOptionOut(value=lang, label=lang, count=0))
    for person_id in filters.autor:
        person = session.get(catalog.Person, person_id)
        result.setdefault("autor", []).append(
            FacetOptionOut(value=str(person_id), label=person.name if person else "Autor", count=0))
    return result


# ------------------------------------------------------------------------------------------------ API

@api_router.get("/estado", response_model=LibraryState, summary="A biblioteca está ligada e disponível?")
def library_state() -> LibraryState:
    if not is_library_enabled():
        return LibraryState(enabled=False, available=False)
    try:
        get_library_engine()
    except LibraryUnavailable:
        return LibraryState(enabled=True, available=False)
    return LibraryState(enabled=True, available=True)


@api_router.get("/inicio", response_model=HomeOut, summary="Áreas, temas, atalhos e livros recentes")
def library_home(session: LibrarySession) -> HomeOut:
    all_terms = list(session.scalars(
        select(Term).options(selectinload(Term.labels)).where(Term.is_active, Term.merged_into_id.is_(None))
        .order_by(Term.position, Term.id)
    ))
    counts = search.term_counts(session, search.Filters(), search.TERM_FACETS)

    def category(term: Term) -> CategoryOut:
        children = [category(c) for c in all_terms if c.parent_id == term.id and counts.get(c.id)]
        return CategoryOut(slug=term.slug, label=terms.preferred_label(term), count=counts[term.id], children=children)

    shortcuts = []
    for term in (t for t in all_terms if t.kind == "atalho" and t.shortcut):
        wanted = {k: tuple(v) for k, v in json.loads(term.shortcut).items()}
        if search.has_results(session, search.Filters(**wanted)):
            shortcuts.append(ShortcutOut(slug=term.slug, label=terms.preferred_label(term),
                                         filters={k: list(v) for k, v in wanted.items()}))
    recent = search.search(session, search.Filters(), sort="recentes", with_facets=False)
    return HomeOut(
        total=recent.total,
        categories=[category(t) for t in all_terms if t.kind == "categoria" and not t.parent_id and counts.get(t.id)],
        themes=_suggestions(session, [t for t in all_terms if t.kind == "tema"], counts)[:24],
        shortcuts=shortcuts, recent=[work_card(w) for w in recent.works[:12]],
    )


@api_router.get("/obras", response_model=WorkListOut, summary="Buscar e filtrar livros",
                dependencies=[Depends(limit_searches)])
def list_works(
    session: LibrarySession,
    filters: Annotated[search.Filters, Depends(read_filters)],
    ordem: Annotated[str, Query(pattern="^(relevancia|recentes|titulo|ano)$")] = "relevancia",
    pagina: Annotated[int, Query(ge=1, le=MAX_PAGE)] = 1,
) -> WorkListOut:
    result = search.search(session, filters, sort=ordem, page=pagina)
    return WorkListOut(
        total=result.total, page=pagina, pages=max(1, -(-result.total // search.PAGE_SIZE)),
        items=[work_card(w) for w in result.works],
        facets={k: [FacetOptionOut(**vars(o)) for o in v] for k, v in result.facets.items()},
        selected=_selected(session, filters),
        suggestions=[SuggestionOut(**_ref(t), count=n) for t, n in search.suggest_terms(session, filters.q)],
    )


@api_router.get("/sugestoes", response_model=list[SuggestionOut], summary="Temas parecidos com o que foi digitado",
                dependencies=[Depends(limit_searches)])
def suggestions(session: LibrarySession, q: Annotated[str, Query(max_length=200)] = "") -> list[SuggestionOut]:
    return [SuggestionOut(**_ref(t), count=n) for t, n in search.suggest_terms(session, q)]


@api_router.get("/obras/{work_id}", response_model=WorkOut, summary="Ficha do livro")
def read_work(session: LibrarySession, work_id: PositiveId) -> WorkOut:
    work = catalog.get_public_work(session, work_id)
    if work is None:
        raise HTTPException(404, detail=NOT_FOUND)
    return WorkOut(
        **work_card(work).model_dump(), original_title=work.original_title, description=work.description,
        people=[PersonOut(id=c.person.id, name=c.person.name, role=c.role, birth_year=c.person.birth_year,
                          death_year=c.person.death_year, is_anonymous=c.person.is_anonymous)
                for c in work.contributions],
        terms=[TermRef(**_ref(x.term)) for x in work.term_links if x.is_direct and x.term.is_active],
        file=file_out(work), has_text=reading.package_path(work) is not None,
        rights=RightsOut(basis=work.rights_basis, license_code=work.license_code, license_url=work.license_url,
                         reviewed=bool(work.rights_note)),
        source_name=work.source_name, source_url=work.source_url, published_at=work.published_at,
        editions=[work_card(w) for w in catalog.editions(session, work)],
        similar=[work_card(w) for w in catalog.similar(session, work)],
    )


@api_router.get("/obras/{work_id}/capa/{key}-{width}.webp", summary="Capa do livro", response_class=FileResponse)
def read_cover(session: LibrarySession, work_id: PositiveId, key: str, width: Literal["240", "600"]) -> FileResponse:
    work = catalog.get_public_work(session, work_id)
    if work is None or key != cover_key(cover_data(work)):
        raise HTTPException(404, detail=NOT_FOUND, headers={"Cache-Control": "no-store"})
    path = cover_file(work, int(width))
    if path is None:
        raise HTTPException(503, detail="Capa indisponível no momento.", headers={"Cache-Control": "no-store"})
    return FileResponse(path, media_type="image/webp",
                        headers={"Cache-Control": "public, max-age=31536000, immutable"})


# ------------------------------------------------------------------------------------------------ modo leitura (spec 136)

# Como no PDF: nada de cópia na Cloudflare, para um livro retirado sumir, e nada nos buscadores (FR-012).
TEXT_HEADERS = {"Cache-Control": "private, max-age=3600", "X-Robots-Tag": "noindex"}
NO_STORE = {"Cache-Control": "no-store"}


def _text_work(session: Session, request: Request, work_id: int) -> Work:
    """Livro publicado, contado no mesmo limite por hora do PDF (FR-009)."""
    work = catalog.get_public_work(session, work_id)
    if work is None or reading.package_path(work) is None:
        raise HTTPException(404, detail=NOT_FOUND, headers=NO_STORE)
    retry = limiter.retry_after(get_client_ip(request), work.id)
    if retry is not None:
        raise HTTPException(429, detail="Limite de livros por hora atingido. Tente mais tarde.",
                            headers={"Retry-After": str(retry), **NO_STORE})
    return work


def _prepared(work: Work) -> FilePath:
    try:
        path = reading.prepared_file(work)
    except reading.ReadingError:
        logger.exception("Texto da obra %s indisponível", work.id)
        raise HTTPException(503, detail="O texto deste livro não está disponível agora.", headers=NO_STORE) from None
    if path is None:
        raise HTTPException(404, detail=NOT_FOUND, headers=NO_STORE)
    return path


@api_router.get("/obras/{work_id}/texto", response_model=ReadingIndexOut, summary="Partes e títulos do texto do livro")
def read_text_index(session: LibrarySession, request: Request, response: Response, work_id: PositiveId) -> dict:
    index = reading.read_index(_prepared(_text_work(session, request, work_id)))
    response.headers.update(TEXT_HEADERS)
    return index


@api_router.get("/obras/{work_id}/texto/{part}", response_model=ReadingPartOut, summary="Uma parte do texto do livro")
def read_text_part(
    session: LibrarySession, request: Request, response: Response, work_id: PositiveId, part: Annotated[int, Path(ge=0, le=100_000)],
) -> ReadingPartOut:
    html = reading.read_part(_prepared(_text_work(session, request, work_id)), part)
    if html is None:
        raise HTTPException(404, detail=NOT_FOUND, headers=NO_STORE)
    limiter.add_bytes(len(html.encode()))
    response.headers.update(TEXT_HEADERS)
    return ReadingPartOut(html=html)


@api_router.get("/obras/{work_id}/texto/imagens/{name}", summary="Imagem do texto do livro", response_class=Response)
def read_text_image(session: LibrarySession, request: Request, work_id: PositiveId, name: str) -> Response:
    found = reading.read_image(_text_work(session, request, work_id), name)
    if found is None:
        raise HTTPException(404, detail=NOT_FOUND, headers=NO_STORE)
    limiter.add_bytes(len(found[0]))
    return Response(found[0], media_type=found[1], headers={**TEXT_HEADERS, "X-Content-Type-Options": "nosniff"})


def _public_term(session: Session, kind: str, slug: str) -> Term:
    term = terms.find_term(session, kind, slug)
    if term is None:
        raise HTTPException(404, detail=NOT_FOUND)
    term = terms.resolve(session, term)
    if not term.is_active:
        raise HTTPException(404, detail=NOT_FOUND)
    return term


@api_router.get("/termos/{kind}/{slug}", response_model=TermOut, summary="Tema ou categoria")
def read_term(session: LibrarySession, kind: str, slug: str) -> TermOut:
    term = _public_term(session, kind, slug)
    children = list(session.scalars(
        select(Term).options(selectinload(Term.labels)).where(Term.parent_id == term.id, Term.is_active)
    ))
    parent = session.get(Term, term.parent_id) if term.parent_id else None
    return TermOut(
        **_ref(term), count=search.published_counts(session, [term.id]).get(term.id, 0),
        synonyms=[x.label for x in term.labels if x.lang == "pt" and not x.is_preferred],
        parent=TermRef(**_ref(parent)) if parent else None, children=_suggestions(session, children),
        related=_suggestions(session, terms.related_terms(session, term.id)),
    )


@api_router.post("/pedidos-de-remocao", status_code=status.HTTP_201_CREATED, summary="Pedir a remoção de um livro")
def create_removal_request(session: LibrarySession, request: Request, payload: RemovalRequestIn) -> dict[str, str]:
    if catalog.get_public_work(session, payload.work_id) is None:
        raise HTTPException(404, detail=NOT_FOUND)
    allowed, retry = request_limiter.check_rate_limit(get_client_ip(request))
    if not allowed:
        raise HTTPException(429, detail="Você já enviou vários pedidos. Tente mais tarde.",
                            headers={"Retry-After": str(retry)})
    session.add(RemovalRequest(**payload.model_dump()))
    session.commit()
    return {"detail": "Pedido recebido. Vamos analisar."}


# ------------------------------------------------------------------------------------------------ arquivo

@page_router.api_route("/arquivo/{file_id}/{name}.pdf", methods=["GET", "HEAD"])
def deliver_file(
    session: LibrarySession, request: Request, file_id: PositiveId, name: str,
    baixar: Annotated[bool, Query()] = False,
) -> Response:
    file = session.scalar(
        select(LibraryFile).join(Work).where(LibraryFile.id == file_id, Work.status == "publicada")
    )
    path = get_store().path_for(file.sha256, file.format) if file is not None else None
    if path is None:
        raise HTTPException(404, detail=NOT_FOUND, headers={"Cache-Control": "no-store"})
    if request.method == "GET":
        retry = limiter.retry_after(get_client_ip(request), file.work_id)
        if retry is not None:
            raise HTTPException(429, detail="Limite de downloads atingido. Tente mais tarde.",
                                headers={"Retry-After": str(retry), "Cache-Control": "no-store"})
        if baixar and request.headers.get("range", "bytes=0-").startswith("bytes=0-"):
            catalog.count_download(session, file.work_id)
            session.commit()
    work = catalog.get_public_work(session, file.work_id)
    filename = pages.file_url(work, file.id).rsplit("/", 1)[1]
    return pdf_response(path, filename, file.sha256, download=baixar)


# ------------------------------------------------------------------------------------------------ páginas

def _page(request: Request, meta: pages.PageMeta, status_code: int = 200) -> HTMLResponse:
    index = request.app.state.frontend_dist / "index.html"
    if not index.is_file():
        raise HTTPException(503, detail="A interface ainda não está compilada.")
    headers = {"Cache-Control": "no-store"}
    if meta.robots or request.url.query:
        headers["X-Robots-Tag"] = "noindex, follow"
    return HTMLResponse(pages.render(index, meta), status_code=status_code, headers=headers)


def _off(request: Request) -> HTMLResponse:
    """Desligada (404) ou indisponível (503): a interface explica, sem dado do catálogo."""
    on = is_library_enabled()
    text = "Biblioteca indisponível no momento." if on else "Página não encontrada."
    meta = pages.PageMeta(request.url.path, "Biblioteca" if on else "Página não encontrada", text,
                          f"<h1>{text}</h1>", robots="noindex")
    return _page(request, meta, 503 if on else 404)


def _missing(request: Request) -> HTMLResponse:
    meta = pages.PageMeta(
        request.url.path, "Não encontrado", "Este livro ou tema não está na biblioteca.",
        '<h1>Não encontrado</h1><p>Este livro ou tema não está na biblioteca.</p>'
        '<p><a href="/biblioteca">Ir para a biblioteca</a></p>', robots="noindex",
    )
    return _page(request, meta, 404)


@page_router.api_route("", methods=["GET", "HEAD"])
def home_page(session: PageSession, request: Request) -> Response:
    if session is None:
        return _off(request)
    recent = search.search(session, search.Filters(), sort="recentes", with_facets=False)
    description = (
        "Livros de domínio público e de acesso livre, em várias línguas, para ler online ou baixar em PDF. "
        "Grátis e sem cadastro."
    )
    body = f"<h1>Biblioteca</h1><p>{description}</p>{pages.work_list(recent.works)}"
    return _page(request, pages.PageMeta("/biblioteca", "Biblioteca de livros livres", description, body))


@page_router.api_route("/sobre", methods=["GET", "HEAD"])
def about_page(session: PageSession, request: Request) -> Response:
    if session is None:
        return _off(request)
    description = (
        "Como escolhemos livros de domínio público e de acesso livre, de onde eles vêm e como pedir a remoção de um."
    )
    robot = (
        "O LeitorumBot traz livros livres do Project Gutenberg pelo catálogo e pelo espelho que a fonte oferece para isso, "
        "um pedido por vez, com pelo menos 5 segundos entre dois arquivos. Ele não envia nenhum dado de quem lê."
    )
    body = f"<h1>Sobre a biblioteca</h1><p>{description}</p><h2>De onde os livros vêm</h2><p>{robot}</p>"
    return _page(request, pages.PageMeta("/biblioteca/sobre", "Sobre a biblioteca", description, body))


@page_router.api_route("/{kind}/{slug}", methods=["GET", "HEAD"])
def catalog_page(session: PageSession, request: Request, kind: str, slug: str) -> Response:
    if session is None:
        return _off(request)
    if kind == "obra":
        return _work_page(session, request, slug)
    if kind not in ("tema", "categoria"):
        return _missing(request)
    try:
        term = _public_term(session, kind, slug)
    except HTTPException:
        return _missing(request)
    if term.slug != slug:
        return RedirectResponse(f"/biblioteca/{kind}/{term.slug}", status_code=301)
    found = search.search(session, search.Filters(**{kind: (slug,)}), sort="recentes", with_facets=False)
    if not found.total:
        return _missing(request)
    label = terms.preferred_label(term)
    count = f"{found.total} livro{'s' if found.total != 1 else ''}"
    description = f"{label}: {count} de acesso livre para ler online ou baixar em PDF, sem cadastro."
    body = (f'<p><a href="/biblioteca">Biblioteca</a></p><h1>{pages.e(label)}</h1><p>{pages.e(description)}</p>'
            f"{pages.work_list(found.works)}")
    return _page(request, pages.PageMeta(f"/biblioteca/{kind}/{slug}", f"Livros sobre {label}", description, body))


def _work_page(session: Session, request: Request, slug: str) -> Response:
    match = re.match(r"(\d{1,18})(?:-|$)", slug)
    work = catalog.get_public_work(session, int(match[1])) if match else None
    if work is None:
        return _missing(request)
    if slug != catalog.public_slug(work):
        return RedirectResponse(f"/biblioteca/obra/{catalog.public_slug(work)}", status_code=301)
    return _page(request, pages.work_meta(work))


@page_router.get("/sitemap.xml")
def library_sitemap(session: LibrarySession) -> Response:
    base = get_app_base_url()
    urls = [(f"{base}/biblioteca", None), (f"{base}/biblioteca/sobre", None)]
    term_rows = session.execute(
        select(Term.kind, Term.slug).join(catalog.WorkTerm, catalog.WorkTerm.term_id == Term.id)
        .join(Work, Work.id == catalog.WorkTerm.work_id)
        .where(Term.kind.in_(("tema", "categoria")), Term.is_active, Work.status == "publicada")
        .group_by(Term.id).order_by(func.count().desc())
    )
    urls += [(f"{base}/biblioteca/{kind}/{slug}", None) for kind, slug in term_rows]
    works = session.execute(
        select(Work.id, Work.slug, Work.updated_at).where(Work.status == "publicada")
        .order_by(Work.published_at.desc()).limit(SITEMAP_LIMIT)
    )
    urls += [(f"{base}/biblioteca/obra/{i}-{slug}", changed.strftime("%Y-%m-%d")) for i, slug, changed in works]
    body = "".join(
        f"<url><loc>{pages.e(loc)}</loc>{f'<lastmod>{date}</lastmod>' if date else ''}</url>\n" for loc, date in urls
    )
    return Response(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{body}</urlset>\n", media_type="application/xml",
    )
