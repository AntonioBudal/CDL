"""``index.html`` com metadados e resumo legível sem JavaScript (FR-013). Tudo o que vem do catálogo sai com escape."""
from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass
from pathlib import Path

from app.core.config import get_app_base_url
from app.library.catalog import author_line, people_by_role, public_slug
from app.library.models import Work
from app.library.terms import preferred_label

LANGUAGES = {
    "pt": "português", "en": "inglês", "es": "espanhol", "fr": "francês", "it": "italiano", "de": "alemão",
    "la": "latim", "nl": "holandês", "ca": "catalão", "gl": "galego", "eo": "esperanto", "fi": "finlandês",
    "sv": "sueco", "da": "dinamarquês", "no": "norueguês", "pl": "polonês", "ru": "russo", "el": "grego",
    "hu": "húngaro", "cs": "tcheco", "zh": "chinês", "ja": "japonês", "tl": "tagalo",
}
ROLE_LABELS = {"tradutor": "Tradução", "organizador": "Organização", "ilustrador": "Ilustração",
               "prefaciador": "Prefácio"}


@dataclass
class PageMeta:
    path: str
    title: str
    description: str
    body: str
    json_ld: dict | None = None
    og_type: str = "website"
    robots: str = ""


def e(value: object) -> str:
    return html.escape(str(value), quote=True)


def render(index_file: Path, meta: PageMeta) -> str:
    page = index_file.read_text(encoding="utf-8")
    url = f"{get_app_base_url()}{meta.path}"
    title = f"{meta.title} — Leitorum"
    # Troca as marcas do index.html; a função evita que o conteúdo seja lido como referência de grupo.
    page = re.sub(r"<title>.*?</title>", lambda _: f"<title>{e(title)}</title>", page, count=1, flags=re.S)
    page = re.sub(r'<link rel="canonical"[^>]*>', lambda _: f'<link rel="canonical" href="{e(url)}" />', page, count=1)
    values = {
        "description": meta.description, "og:title": title, "og:description": meta.description, "og:url": url,
        "og:type": meta.og_type, "twitter:title": title, "twitter:description": meta.description,
    }
    for name, value in values.items():
        pattern = rf'(<meta (?:name|property)="{re.escape(name)}" content=")[^"]*(")'
        page = re.sub(pattern, lambda m, v=value: f"{m[1]}{e(v)}{m[2]}", page, count=1)
    if meta.robots:
        page = page.replace("</title>", f'</title>\n    <meta name="robots" content="{e(meta.robots)}" />', 1)
    if meta.json_ld is not None:
        data = json.dumps(meta.json_ld, ensure_ascii=False).replace("<", "\\u003c")
        page = re.sub(r'(<script id="schema-json-ld"[^>]*>).*?(</script>)', lambda m: f"{m[1]}{data}{m[2]}", page,
                      count=1, flags=re.S)
    return re.sub(r'(<div id="app">).*?(</div>\s*(?:<script|</body>))',
                  lambda m: f"{m[1]}<main>{meta.body}</main>{m[2]}", page, count=1, flags=re.S)


def language_name(code: str) -> str:
    return LANGUAGES.get(code.split("-")[0], code)


def work_list(works: list[Work]) -> str:
    items = "".join(
        f'<li><a href="/biblioteca/obra/{e(public_slug(w))}">{e(w.title)}</a>'
        + (f" — {e(author_line(w))}" if author_line(w) else "") + f" ({e(language_name(w.language))})</li>"
        for w in works
    )
    return f"<ul>{items}</ul>" if items else ""


def work_meta(work: Work) -> PageMeta:
    authors = author_line(work)
    pages = next((f.pages for f in work.files if f.pages), None)
    facts = [f"em {language_name(work.language)}"] + ([f"{pages} páginas"] if pages else [])
    by = f" de {authors}" if authors else ""
    summary = " ".join(work.description.split()) or (
        f"Leia online ou baixe grátis {work.title}{by}, {', '.join(facts)}. Sem cadastro."
    )
    description = summary if len(summary) <= 180 else summary[:177].rsplit(" ", 1)[0] + "…"
    terms = "".join(
        f'<li><a href="/biblioteca/{link.kind}/{e(link.term.slug)}">{e(preferred_label(link.term))}</a></li>'
        if link.kind in ("categoria", "tema") else f"<li>{e(preferred_label(link.term))}</li>"
        for link in work.term_links if link.is_direct and link.term.is_active
    )
    people = "".join(
        f"<p>{ROLE_LABELS[role]}: {e(', '.join(p.name for p in people_by_role(work, role)))}</p>"
        for role in ROLE_LABELS if people_by_role(work, role)
    )
    slug = public_slug(work)
    body = (
        f'<p><a href="/biblioteca">Biblioteca</a></p><h1>{e(work.title)}</h1>'
        + (f"<p>{e(work.subtitle)}</p>" if work.subtitle else "") + (f"<p>{e(authors)}</p>" if authors else "")
        + people + f"<p>{e(summary)}</p>"
        + "".join(f'<p><a href="{e(file_url(work, f.id))}">Baixar PDF</a></p>' for f in work.files[:1])
        + (f"<ul>{terms}</ul>" if terms else "")
    )
    def person(p):
        return {"@type": "Person", "name": p.name} | ({"deathDate": str(p.death_year)} if p.death_year else {})

    data = {
        "@context": "https://schema.org", "@type": "Book", "name": work.title, "inLanguage": work.language,
        "url": f"{get_app_base_url()}/biblioteca/obra/{slug}", "isAccessibleForFree": True, "bookFormat":
        "https://schema.org/EBook", "author": [person(p) for p in people_by_role(work, "autor")],
    }
    if translators := people_by_role(work, "tradutor"):
        data["translator"] = [person(p) for p in translators]
    if work.year:
        data["datePublished"] = str(work.year)
    if pages:
        data["numberOfPages"] = pages
    if work.license_url:
        data["license"] = work.license_url
    title = f"{work.title}, {authors}" if authors else work.title
    return PageMeta(f"/biblioteca/obra/{slug}", title, description, body, data, og_type="book")


def file_url(work: Work, file_id: int) -> str:
    from app.library.text import slugify

    author = slugify(author_line(work), fallback="", limit=40)
    name = "-".join(x for x in (author, work.slug) if x)
    return f"/biblioteca/arquivo/{file_id}/{name}.pdf"
