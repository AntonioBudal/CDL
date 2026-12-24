"""Conector do Project Gutenberg: lê o catálogo RDF oficial em fluxo, uma ficha por vez.

O site não aceita robôs nas páginas. Usamos só o catálogo oficial e o espelho do próprio projeto que traz os arquivos
gerados (https://www.gutenberg.org/policy/robot_access.html, lida em 2026-12-23).
"""
from __future__ import annotations

import re
import tarfile
from collections.abc import Iterator
from pathlib import Path
from xml.etree import ElementTree

from app.library.catalog import PersonInput
from app.library.collector.connector import UNNAMED_TRANSLATOR, Candidate, Limits

RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
DC = "{http://purl.org/dc/terms/}"
PG = "{http://www.gutenberg.org/2009/pgterms/}"
DCAM = "{http://purl.org/dc/dcam/}"
MARCREL = "{http://id.loc.gov/vocabulary/relators/}"
PUBLIC_DOMAIN = "Public domain in the USA."
MAX_RECORD = 5 * 1024 * 1024
MAX_HTML_ZIP = 60 * 1024 * 1024
# O site é aberto e sem idade mínima, e parte destes livros põe crianças em cena. O administrador pode cadastrar à mão.
ADULT = re.compile(r"\berotic|\bpornogra|^Category: Sexuality & Erotica$", re.IGNORECASE)
MIRROR = "https://gutenberg.pglaf.org/cache/epub/{code}/pg{code}-h.zip"

# Quem só imprimiu ou publicou não tem direito de autor sobre o texto. Todo outro papel conta na regra de direitos.
IGNORED_ROLES = {"pbl", "prt", "dst"}
ROLES = {"cre": "autor", "aut": "autor", "trl": "tradutor", "ill": "ilustrador", "art": "ilustrador",
         "pht": "ilustrador", "egr": "ilustrador", "aui": "prefaciador", "win": "prefaciador", "aft": "prefaciador"}
OTHER_ROLE = "organizador"
ANONYMOUS = {"anonymous", "various", "unknown", "anonyme", "anonimo", "anônimo", "anonym", "unbekannt"}
SUFFIXES = {"jr.", "jr", "sr.", "sr", "ii", "iii", "iv", "filho", "neto", "júnior", "junior", "fils", "père"}

# Classes de literatura e as línguas em que as obras delas foram escritas: fora disso, é tradução.
LITERATURE_LANGUAGES = {
    "PA": {"la", "grc", "el"}, "PQ": {"fr", "it", "es", "pt", "oc", "ca", "gl", "frp", "nap", "scn", "fur", "an", "ast"},
    "PR": {"en", "ang", "enm", "sco", "cy", "ga", "gd"}, "PS": {"en"},
    "PG": {"ru", "pl", "cs", "sr", "bg", "uk", "sl", "hr", "sk", "lt"},
    "PT": {"de", "nl", "af", "da", "no", "nb", "nn", "sv", "is", "fy", "nds", "gsw", "yi"},
}
# A estante diz de que literatura o livro é; a classe PQ sozinha não separa o francês do espanhol, por exemplo.
ENGLISH = {"en", "enm", "ang", "sco", "cy", "ga", "gd"}
SHELF_LANGUAGES = {
    "Category: French Literature": {"fr", "oc", "frp"}, "Category: German Literature": {"de", "nds", "gsw"},
    "Category: Russian Literature": {"ru"}, "Category: British Literature": ENGLISH, "Category: American Literature": ENGLISH,
}
# Línguas em que um autor morto antes do ano 1000 pode ser lido no original ("el" é o grego de hoje; o antigo é "grc").
ANCIENT_LANGUAGES = {"la", "grc", "zh", "he", "sa", "ar", "fa", "ja", "syc", "arc", "pi"}
TRANSLATION_SIGNS = re.compile(r"translations? into|translated (?:by|from)|traduit|tradu[cçz]|übersetz|tradott|vertaald", re.I)


def _texts(node, path: str) -> list[str]:
    return [" ".join(x.text.split()) for x in node.iterfind(path) if x.text and x.text.strip()]


def _year(node, path: str) -> int | None:
    found = re.match(r"-?\d{1,4}", next(iter(_texts(node, path)), ""))
    return int(found[0]) if found else None


RULER = re.compile(
    r"(?:Emperor|Empress|King|Queen|Prince|Princess|Pope|Duke|Duchess|Khan|Rei|Rainha|Imperador|Rey|Reina|Roi|Reine)"
    r"\s+(?:(?:consort\s+)?of|de|do|du)\s+\S", re.I)


def display_name(name: str) -> str:
    """"Forster, E. M. (Edward Morgan)" -> "E. M. Forster". A forma original fica nos nomes alternativos."""
    clean = " ".join(re.sub(r"\([^)]*\)", " ", name).split())
    parts = [p.strip() for p in clean.split(",") if p.strip()]
    if len(parts) < 2:
        return clean or name
    if parts[1].lower() in SUFFIXES or re.match(r"(?:of|the)\s", parts[1]):
        return " ".join(parts[:2])  # "Pliny, the Elder", "Lucian, of Samosata"
    if RULER.match(parts[1]):
        return parts[0]  # "Marcus Aurelius, Emperor of Rome"
    if parts[1].endswith(f" {parts[0]}"):
        return parts[1]  # "Almeida Garrett, João … de Almeida Garrett"
    suffix = [p for p in parts[2:] if p.lower() in SUFFIXES]
    return " ".join([parts[1], parts[0], *suffix])


def _people(book) -> list[PersonInput]:
    people = []
    for node in book:
        code = "cre" if node.tag == f"{DC}creator" else node.tag[len(MARCREL):] if node.tag.startswith(MARCREL) else ""
        if not code or code in IGNORED_ROLES:
            continue
        agent = node.find(f"{PG}agent")
        names = _texts(agent, f"{PG}name") if agent is not None else []
        if not names:
            # Pessoa citada só por referência: conta, sem ano, e por isso vai para conferência.
            people.append(PersonInput("Pessoa sem nome na fonte", ROLES.get(code, OTHER_ROLE), is_anonymous=True))
            continue
        shown = display_name(names[0])
        aliases = dict.fromkeys(a for a in [names[0], *_texts(agent, f"{PG}alias")] if a != shown)
        people.append(PersonInput(
            shown, ROLES.get(code, OTHER_ROLE), _year(agent, f"{PG}birthdate"), _year(agent, f"{PG}deathdate"),
            "; ".join(aliases)[:1000], names[0].lower() in ANONYMOUS))
    return people


def _subjects(book) -> list[tuple[str, str]]:
    result = []
    for tag, default in ((f"{DC}subject", ""), (f"{PG}bookshelf", "estante")):
        for node in book.iterfind(f"{tag}/{RDF}Description"):
            member = node.find(f"{DCAM}memberOf")
            scheme = default or (member.get(f"{RDF}resource", "") if member is not None else "").rsplit("/", 1)[-1].lower()
            result += [(scheme, value) for value in _texts(node, f"{RDF}value") if scheme in ("lcc", "lcsh", "estante")]
    return list(dict.fromkeys(result))


def _doubts(language: str, people: list[PersonInput], subjects: list[tuple[str, str]], extra: list[str]) -> list[str]:
    if any(p.role == "tradutor" for p in people):
        return []
    for scheme, value in subjects:
        expected = LITERATURE_LANGUAGES.get(value[:2]) if scheme == "lcc" else SHELF_LANGUAGES.get(value)
        if expected and language not in expected:
            return [UNNAMED_TRANSLATOR]
    authors = [p for p in people if p.role == "autor"]
    if authors and language not in ANCIENT_LANGUAGES and all(p.death_year is not None and p.death_year < 1000 for p in authors):
        return [UNNAMED_TRANSLATOR]
    if any(TRANSLATION_SIGNS.search(t) for t in [*extra, *(v for s, v in subjects if s == "lcsh")]):
        return [UNNAMED_TRANSLATOR]
    return []


def parse_record(data: bytes) -> Candidate | None:
    """Uma ficha RDF. Recusa DOCTYPE e entidades: o arquivo vem da rede."""
    if len(data) > MAX_RECORD or b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        return None
    try:
        book = ElementTree.fromstring(data).find(f"{PG}ebook")
    except ElementTree.ParseError:
        return None
    code = book.get(f"{RDF}about", "").rsplit("/", 1)[-1] if book is not None else ""
    if not code.isdigit():
        return None
    # O subtítulo vem em outra linha ou depois do código de biblioteca "$b".
    titles = [t.strip(" :;/") for x in book.iterfind(f"{DC}title") for t in re.split(r"[\r\n]+|\$[a-z]\b", x.text or "")]
    titles = [t for t in titles if t]
    languages = _texts(book, f"{DC}language/{RDF}Description/{RDF}value")
    language = languages[0].lower() if languages else ""
    people, subjects = _people(book), _subjects(book)
    kinds = _texts(book, f"{DC}type/{RDF}Description/{RDF}value")
    size, listed = 0, False
    for file in book.iterfind(f"{DC}hasFormat/{PG}file"):
        if re.search(rf"/cache/epub/{code}/pg{code}-h\.zip$", file.get(f"{RDF}about", "")):
            listed, size = True, int(next(iter(_texts(file, f"{DC}extent")), "0") or 0)
    published = " ".join(_texts(book, f"{PG}marc260"))
    years = [int(y) for y in re.findall(r"\b(1[4-9]\d\d)\b", published)]
    refusal = ""
    if _texts(book, f"{DC}rights") != [PUBLIC_DOMAIN]:
        refusal = "A fonte não informa domínio público."
    elif kinds != ["Text"]:
        refusal = "Não é um livro de texto."
    elif not titles or not language:
        refusal = "Ficha sem título ou sem língua."
    elif len(languages) > 1:
        refusal = "Livro em mais de uma língua."
    elif any(ADULT.search(value) for scheme, value in subjects if scheme != "lcc"):
        refusal = "Conteúdo adulto: o coletor não traz."
    elif not listed:
        refusal = "A fonte não oferece o livro em HTML."
    elif size > MAX_HTML_ZIP:
        refusal = "Livro grande demais."
    return Candidate(
        source="gutenberg", code=code, title=" ".join(titles[0].split())[:500] if titles else "",
        subtitle=" ".join(" ".join(titles[1:]).split())[:500], language=language, people=people,
        year=min(years) if years else None, subjects=subjects,
        downloads=int(next(iter(_texts(book, f"{PG}downloads")), "0") or 0),
        file_url=MIRROR.format(code=code) if listed else "", file_size=size,
        page_url=f"https://www.gutenberg.org/ebooks/{code}", refusal=refusal,
        doubts=_doubts(language, people, subjects, [*titles, *_texts(book, f"{PG}marc240")]),
    )


class GutenbergConnector:
    source = "gutenberg"
    name = "Project Gutenberg"
    limits = Limits(hosts=frozenset({"www.gutenberg.org", "gutenberg.pglaf.org"}))
    catalog_url = "https://www.gutenberg.org/cache/epub/feeds/rdf-files.tar.bz2"

    def list_candidates(self, catalog: Path) -> Iterator[Candidate]:
        with tarfile.open(catalog, "r|bz2") as archive:
            for member in archive:
                if not member.isfile() or not member.name.endswith(".rdf") or member.size > MAX_RECORD:
                    continue
                handle = archive.extractfile(member)
                candidate = parse_record(handle.read()) if handle else None
                if candidate is not None:
                    yield candidate
