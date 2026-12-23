"""Spec 130 §2: regra de direitos, inclusive nas viradas de ano (SC-003)."""
from datetime import date

import pytest

from app.library.rights import CONFERIR, LIVRE, RECUSADO, PersonRights, evaluate_rights


def person(death, role="autor", **extra):
    return PersonRights("Pessoa Fictícia", role, death, **extra)


@pytest.mark.parametrize(("today", "death", "expected"), [
    (date(2026, 12, 31), 1955, LIVRE), (date(2026, 12, 31), 1956, CONFERIR),
    (date(2027, 1, 1), 1956, LIVRE), (date(2027, 1, 1), 1957, CONFERIR), (date(2026, 1, 1), 1955, LIVRE),
])
def test_year_boundary(today, death, expected):
    assert evaluate_rights([person(death)], "", "", today).status == expected


@pytest.mark.parametrize("role", ["tradutor", "organizador", "ilustrador", "prefaciador"])
def test_every_role_counts(role):
    today = date(2026, 12, 23)
    assert evaluate_rights([person(1908), person(1960, role)], "", "", today).status == CONFERIR
    assert evaluate_rights([person(1908), person(None, role)], "", "", today).status == CONFERIR
    assert evaluate_rights([person(1908), person(1940, role)], "", "", today).status == LIVRE


@pytest.mark.parametrize("people", [
    [], [person(None)], [person(1900, is_anonymous=True)], [person(1900, "tradutor")],
    [person(1800, birth_year=1850)], [person(2150)],
])
def test_doubt_goes_to_review(people):
    result = evaluate_rights(people, "", "", date(2026, 12, 23))
    assert result.status == CONFERIR and result.reasons


@pytest.mark.parametrize(("code", "url", "expected"), [
    ("cc-by", "https://creativecommons.org/licenses/by/4.0/", LIVRE), ("CC0", "https://exemplo.test/cc0", LIVRE),
    ("cc-by", "", CONFERIR), ("cc-by", "javascript:alert(1)", CONFERIR),
    ("cc-by-nc", "https://exemplo.test/nc", CONFERIR), ("inventada", "https://exemplo.test", CONFERIR),
    ("reservados", "https://exemplo.test", RECUSADO),
])
def test_licenses(code, url, expected):
    assert evaluate_rights([person(None)], code, url, date(2026, 12, 23)).status == expected
