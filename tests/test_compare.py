from samepage.compare import compare
from samepage.extract import Block, Page
from samepage.report import build, group


def page(*texts, section="Intro"):
    return Page("Form", None, tuple(Block(section, t) for t in texts))


def found(en, es):
    return [(f.type, f.kind) for f in compare("i-1", en, es)]


def test_faithful_translation_has_no_findings():
    en = page("File within 30 days of Nov. 16, 2026. The fee is $50.")
    es = page("Presente dentro de 30 días del 16 de noviembre de 2026. La tarifa es $50.")
    assert found(en, es) == []


def test_different_edition_dates_are_one_finding():
    en = page("12/03/26.", section="Edition Date")
    es = page("07/22/25.", section="Fecha de Edición")
    assert found(en, es) == [("changed", "edition")]


def test_changed_fee_in_matching_paragraphs_is_one_finding():
    assert found(page("The fee is $50."), page("La tarifa es $60.")) == [("changed", "money")]


def test_changed_fee_is_not_paired_when_paragraphs_do_not_line_up():
    assert found(page("The fee is $50."), page("Aviso", "La tarifa es $60.")) == [
        ("missing_in_spanish", "money"),
        ("only_in_spanish", "money"),
    ]


def test_day_first_date_is_a_format_problem_not_a_wrong_date():
    assert found(page("the 09/15/26 edition"), page("la edición del 15/09/26")) == [
        ("date_format", "date")
    ]


def test_day_first_edition_date_is_also_a_format_problem():
    en = page("01/20/25.", section="Edition Date")
    es = page("20/01/25.", section="Fecha de Edición")
    assert found(en, es) == [("date_format", "date")]


def test_day_first_slip_that_is_still_a_real_date_is_explained():
    en = page("Use the 12/03/26 edition.")
    es = page("Use la edición del 12/03/26.", "Solo aceptaremos la edición del 03/12/26.")
    [finding] = compare("i-1", en, es)
    assert (finding.type, finding.spanish["raw"]) == ("date_format", "03/12/26")
    assert finding.english["raw"] == "12/03/26"


def test_matching_paragraph_is_shown_for_a_form_number_typo():
    en = page("Form I-765", "Such as Form I-765.")
    es = page("Formulario I-765", "Como el Formulario I-764.")
    [finding] = compare("i-1", en, es)
    assert finding.type == "only_in_spanish"
    assert finding.beside == "Such as Form I-765."


def test_age_without_unit_matches_spanish_age():
    assert found(page("a child under 21"), page("un hijo menor de 21 años")) == []


def test_facts_in_one_paragraph_become_one_issue():
    findings = compare("i-1", page("Nothing"), page("Espere 10 días y pague $5."))
    [issue] = group(findings)
    assert issue["kinds"] == ["money", "duration"]
    assert issue["spanish"]["raws"] == ["$5", "10 días"]


def test_human_reviews_are_attached_by_issue_id():
    en, es = page("Pay $5."), page("Pague.")
    snap = {
        "slug": "i-1",
        "fetched_at": "2026-01-01T00:00:00+00:00",
        "en": {"url": "e", "page": en.to_dict()},
        "es": {"url": "s", "page": es.to_dict()},
    }
    data = build([snap], {"i-1-missing_in_spanish-money-5": "real"})
    assert data["issues"][0]["review"] == "real"
    assert data["pages"][0]["issues"] == 1


def test_form_numbers_are_compared_only_when_the_pages_line_up():
    en = page("Use Form I-912.")
    assert found(en, page("Use el Formulario I-913.")) == [("changed", "form")]
    assert found(en, page("Aviso", "Use el Formulario I-913.")) == []


def test_clearest_mismatches_are_listed_first():
    en = page("Pay $5.", "12/03/26.", section="Edition Date")
    es = page("Pague.", "07/22/25.", "Aviso", section="Fecha de Edición")
    snap = {
        "slug": "i-1",
        "fetched_at": "2026-01-01T00:00:00+00:00",
        "en": {"url": "e", "page": en.to_dict()},
        "es": {"url": "s", "page": es.to_dict()},
    }
    assert [i["type"] for i in build([snap], {})["issues"]] == ["changed", "missing_in_spanish"]
