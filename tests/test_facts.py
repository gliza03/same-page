import pytest

from samepage.facts import find_facts


def values(text, kind):
    return [f.value for f in find_facts(text) if f.kind == kind and not f.weak]


@pytest.mark.parametrize(
    ("english", "spanish", "kind", "value"),
    [
        ("Nov. 16, 2026", "16 de noviembre de 2026", "date", "2026-11-16"),
        ("May 1, 2026", "1º de mayo del 2026", "date", "2026-05-01"),
        ("04/22/26", "04/22/26", "date", "2026-04-22"),
        ("within 30 days", "dentro de 30 días", "duration", "30 day"),
        ("two years", "dos años", "duration", "2 year"),
        ("a 2-year card", "una tarjeta de 2 años", "duration", "2 year"),
        ("$1,440.00", "$1,440", "money", "1440"),
        ("5 percent", "5 por ciento", "percent", "5"),
        ("800-375-5283", "(800) 375-5283", "phone", "800-375-5283"),
    ],
)
def test_both_languages_give_the_same_value(english, spanish, kind, value):
    assert values(english, kind) == [value]
    assert values(spanish, kind) == [value]


def test_day_first_date_is_understood_and_marked():
    [fact] = find_facts("la edición del 15/09/26")
    assert (fact.value, fact.day_first) == ("2026-09-15", True)


def test_impossible_date_is_ignored():
    assert values("99/99/26", "date") == []


def test_worded_one_is_too_vague_to_raise_an_alarm():
    [fact] = find_facts("un día festivo")
    assert fact.weak


def test_age_without_a_unit_is_kept_as_weak_evidence():
    assert [(f.value, f.weak) for f in find_facts("a child under 21")] == [("21 year", True)]


def test_visa_classes_are_not_form_numbers():
    assert values("G-1 and N-9 holders file Form I-9 or Form I-566", "form") == ["I-9", "I-566"]
