from samepage.extract import Block, Page
from samepage.measure import NUMBER, describe, run


def snapshot():
    en = Page(
        "Form", None, (Block("Intro", "Pay $50 within 30 days with Form I-912. Mail to Box 21."),)
    )
    es = Page(
        "Form",
        None,
        (Block("Intro", "Pague $50 en 30 días con el Formulario I-912. Envíe al Box 21."),),
    )
    return {
        "slug": "i-1",
        "en": {"page": en.to_dict()},
        "es": {"page": es.to_dict()},
    }


def test_describes_numbers_by_their_neighbours():
    text = "Pague $1,440 en 30 días, Formulario I-912, 16 de mayo de 2026, 07/22/25"
    kinds = [describe(text, *m.span()) for m in NUMBER.finditer(text)]
    assert (
        kinds
        == ["dollar amount"] * 2
        + ["time limit or age", "form number"]
        + ["written date"] * 2
        + ["numeric date"] * 3
    )


def test_score_counts_known_kinds_and_admits_the_blind_spot():
    score = run([snapshot()])
    assert score["by_kind"]["dollar amount"] == {"caught": 1, "planted": 1}
    assert score["by_kind"]["time limit or age"] == {"caught": 1, "planted": 1}
    assert score["by_kind"]["form number"] == {"caught": 1, "planted": 1}
    assert score["by_kind"]["other number"] == {"caught": 0, "planted": 1}


def test_same_seed_gives_the_same_score():
    assert run([snapshot()]) == run([snapshot()])
