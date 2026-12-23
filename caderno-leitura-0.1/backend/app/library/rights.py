"""Regra de direitos (spec 130 §2): único caminho para publicar, inclusive para o coletor.

Domínio público no Brasil (Lei 9.610/1998, art. 41): 70 anos contados de 1º de janeiro do ano seguinte à morte, ou seja,
ano da morte <= ano atual - 71. Vale para todas as pessoas com participação. Regra de prudência, não parecer jurídico.
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

LIVRE, CONFERIR, RECUSADO = "livre", "conferir", "recusado"
PUBLIC_DOMAIN, OPEN_LICENSE = "dominio_publico", "licenca_aberta"

# Permitem redistribuir o arquivo sem alteração. As "NC" vão para conferência: o Leitorum não é comercial, mas a
# decisão é do administrador.
OPEN_LICENSES = {"cc0": "CC0", "cc-by": "CC BY", "cc-by-sa": "CC BY-SA", "cc-by-nd": "CC BY-ND"}
REVIEW_LICENSES = {"cc-by-nc": "CC BY-NC", "cc-by-nc-sa": "CC BY-NC-SA", "cc-by-nc-nd": "CC BY-NC-ND"}
ALL_RIGHTS_RESERVED = "reservados"


@dataclass(frozen=True)
class PersonRights:
    name: str
    role: str
    death_year: int | None
    birth_year: int | None = None
    is_anonymous: bool = False


@dataclass(frozen=True)
class RightsResult:
    status: str
    basis: str
    reasons: tuple[str, ...] = ()


def last_free_death_year(today: date) -> int:
    return today.year - 71


def evaluate_rights(
    people: Iterable[PersonRights], license_code: str, license_url: str, today: date
) -> RightsResult:
    code = (license_code or "").strip().lower()
    if code == ALL_RIGHTS_RESERVED:
        return RightsResult(RECUSADO, "", ("A fonte informa que todos os direitos são reservados.",))
    if code:
        if code in OPEN_LICENSES:
            if not license_url.strip().lower().startswith("https://"):
                return RightsResult(CONFERIR, "", ("Falta o endereço (https) da licença.",))
            return RightsResult(LIVRE, OPEN_LICENSE)
        if code in REVIEW_LICENSES:
            return RightsResult(CONFERIR, "", (f"A licença {REVIEW_LICENSES[code]} restringe o uso comercial.",))
        return RightsResult(CONFERIR, "", ("Licença desconhecida.",))

    entries = list(people)
    reasons: list[str] = []
    if not any(p.role in ("autor", "organizador") for p in entries):
        reasons.append("Falta o autor.")
    limit = last_free_death_year(today)
    for p in entries:
        who = f"{p.name} ({p.role})"
        if p.is_anonymous:
            reasons.append(f"{who}: autoria anônima ou desconhecida.")
        elif p.death_year is None:
            reasons.append(f"{who}: falta o ano da morte.")
        elif p.birth_year is not None and p.death_year < p.birth_year:
            reasons.append(f"{who}: ano da morte anterior ao do nascimento.")
        elif p.death_year > today.year:
            reasons.append(f"{who}: ano da morte no futuro.")
        elif p.death_year > limit:
            reasons.append(f"{who}: morte em {p.death_year}; livre só a partir de {p.death_year + 71}.")
    if reasons:
        return RightsResult(CONFERIR, "", tuple(reasons))
    return RightsResult(LIVRE, PUBLIC_DOMAIN)
