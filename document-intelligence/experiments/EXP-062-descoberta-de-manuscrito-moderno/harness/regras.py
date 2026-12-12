"""EXP-062 — regras puras da descoberta: licença por item, mínimo seguro de pessoas, filtros da
triagem, estimativa com *bootstrap* e o portão G1–G3. Sem rede e sem imagens (testadas).
"""

from __future__ import annotations

import random
import re
import statistics

# --- licença (§3 da spec) ---------------------------------------------------------------------

APPROVED, PENDING = "APPROVED", "PENDING_REVIEW"
_PD = re.compile(
    r"(public[ _-]?domain|dom[ií]nio[ _-]?p[uú]blico|^pd([-_ ]|$)|^cc0|/publicdomain/(zero|mark)/)",
    re.I,
)


def classify_license(text: str | None, on_item: bool) -> tuple[str, str]:
    """Licença declarada → (situação, rótulo curto). Só conta o que está **no item**; o que só está
    na coleção, ND, "só pesquisa", "sem restrições conhecidas" ou nada viram ``PENDING_REVIEW``."""
    if not text or not text.strip():
        return PENDING, "sem licença"
    raw = text.strip()
    low = raw.lower()
    if "no known copyright" in low or "sem restrições conhecidas" in low:
        return PENDING, "sem restrições conhecidas"
    if "research" in low or "pesquisa" in low:
        return PENDING, "só pesquisa"
    if _PD.search(low):
        label = "CC0" if "cc0" in low or "/zero/" in low else "domínio público"
    elif "creativecommons.org/licenses/" in low or re.search(r"\bcc[ -]?by\b", low):
        match = re.search(r"licenses/([a-z-]+)/", low) or re.search(
            r"cc[ -]?(by(?:[- ](?:nc|sa|nd))*)", low
        )
        parts = match.group(1).replace(" ", "-").upper() if match else "BY"
        label = "CC " + parts
        if "ND" in parts.split("-"):
            return PENDING, label
    else:
        return PENDING, f"outra: {raw[:40]}"
    if not on_item:
        return PENDING, label + " (só na coleção)"
    return APPROVED, label


# --- pessoas ----------------------------------------------------------------------------------

DOCS_PER_PERSON = 10


def min_people(authors: list[str | None], documents: int) -> int:
    """Mínimo seguro: autores/remetentes distintos dos metadados; sem nenhum, documentos ÷ 10.
    Nunca conta páginas como pessoas."""
    named = {a.strip().lower() for a in authors if a and a.strip()}
    named -= {"unknown", "desconhecido", "anonymous", "anônimo", "anonimo", "?"}
    if named:
        return len(named)
    return documents // DOCS_PER_PERSON


# --- triagem ----------------------------------------------------------------------------------

MIN_H, MAX_H, MIN_RATIO, MIN_LETTERS = 20, 200, 3.0, 3


def useful_line(height: float, width: float, text: str) -> bool:
    """Altura 20–200 px, proporção ≥ 3:1 e ≥ 3 letras lidas."""
    letters = sum(ch.isalpha() for ch in text)
    return MIN_H <= height <= MAX_H and width >= MIN_RATIO * height and letters >= MIN_LETTERS


def printed_page(confidences: list[float], limit: float) -> bool:
    """Página provavelmente impressa: mediana da confiança das linhas ≥ limite (desvio 1: a regra
    por linha da spec não separava; ver o relatório)."""
    return bool(confidences) and statistics.median(confidences) >= limit


def useful_on_page(lines: list[dict], limit: float) -> int:
    """Linhas úteis de uma página lida pelo motor (``bbox`` x0, y0, x1, y1; ``text``;
    ``confidence``). Página impressa conta zero."""
    if printed_page([ln["confidence"] for ln in lines], limit):
        return 0
    return sum(
        useful_line(ln["bbox"][3] - ln["bbox"][1], ln["bbox"][2] - ln["bbox"][0], ln["text"])
        for ln in lines
    )


def people_in_use(people: int, useful_fraction: float) -> int:
    """Pessoas da fonte × fração dos itens sorteados com alguma linha útil, para baixo: numa fonte
    quase toda impressa, os autores dos impressos não contam."""
    return int(people * useful_fraction)


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round(q * (len(ordered) - 1))))
    return ordered[index]


# --- estimativa e portão ----------------------------------------------------------------------

G1_LINES, G2_PEOPLE, G3_GB = 6000, 50, 30.0
BOOT, SEED = 2000, "exp-062"


def estimate(useful_per_page: list[int], pages_in_scope: int, seed: str = SEED) -> dict:
    """Linhas úteis da fonte = páginas no escopo × média de linhas úteis por página da amostra,
    com intervalo de 90 % por *bootstrap* das páginas."""
    if not useful_per_page:
        return {"media": 0.0, "baixo": 0.0, "alto": 0.0}
    rng = random.Random(seed)
    n = len(useful_per_page)
    means = sorted(statistics.fmean(rng.choices(useful_per_page, k=n)) for _ in range(BOOT))
    mean = statistics.fmean(useful_per_page)
    return {
        "media": round(mean * pages_in_scope, 1),
        "baixo": round(percentile(means, 0.05) * pages_in_scope, 1),
        "alto": round(percentile(means, 0.95) * pages_in_scope, 1),
    }


def gate(sources: list[dict]) -> dict:
    """``sources``: as fontes ``APPROVED`` com ``baixo`` (linhas), ``pessoas`` e ``gb``. G1 soma o
    limite de baixo; G2 e G3 olham as mesmas fontes."""
    counted = [s for s in sources if s["situacao"] == APPROVED and s["baixo"] > 0]
    lines = round(sum(s["baixo"] for s in counted), 1)
    people = sum(s["pessoas"] for s in counted)
    gb = round(sum(s["gb"] for s in counted), 2)
    g1, g2, g3 = lines >= G1_LINES, people >= G2_PEOPLE, gb <= G3_GB
    return {
        "linhas_baixo": lines,
        "pessoas": people,
        "gb": gb,
        "fontes": [s["nome"] for s in counted],
        "G1": g1,
        "G2": g2,
        "G3": g3,
        "decisao": "propor_exp063_com_fontes" if (g1 and g2 and g3) else "coleta_encerrada",
    }
