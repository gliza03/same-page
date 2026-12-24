"""Goals for samepage/align.py. Run one step at a time with ``pytest -k step1``."""

from samepage.align import align, similarity
from samepage.extract import Block


def blocks(*texts):
    return [Block("Section", text) for text in texts]


FEE_EN, FEE_ES = blocks("The fee is $50.", "La tarifa es $50.")
WAIT_EN, WAIT_ES = blocks("Wait 30 days.", "Espere 30 días.")
SIGN_EN, SIGN_ES = blocks(
    "Do not forget to sign your form. We will reject any form that is not signed.",
    "No olvide firmar su formulario. Rechazaremos todo formulario que no esté firmado.",
)
NEWS_ES = Block("Section", "A partir del 21 de diciembre de 2026 habrá una nueva edición.")


def test_step1_shared_fact_beats_a_different_fact():
    assert similarity(FEE_EN, FEE_ES) > similarity(FEE_EN, WAIT_ES)


def test_step1_similar_length_beats_very_different_length():
    assert similarity(SIGN_EN, SIGN_ES) > similarity(SIGN_EN, Block("Section", "Sí"))


def test_step2_identical_layout_matches_one_to_one():
    assert align([FEE_EN, WAIT_EN, SIGN_EN], [FEE_ES, WAIT_ES, SIGN_ES]) == [(0, 0), (1, 1), (2, 2)]


def test_step2_empty_page_matches_nothing():
    assert align([], [FEE_ES]) == []
    assert align([FEE_EN], []) == []


def test_step3_extra_spanish_paragraph_is_skipped():
    spanish = [FEE_ES, NEWS_ES, WAIT_ES, SIGN_ES]
    assert align([FEE_EN, WAIT_EN, SIGN_EN], spanish) == [(0, 0), (1, 2), (2, 3)]


def test_step3_paragraph_missing_in_spanish_is_skipped():
    assert align([FEE_EN, WAIT_EN, SIGN_EN], [FEE_ES, SIGN_ES]) == [(0, 0), (2, 1)]


def test_step3_wrong_number_still_matches_its_paragraph():
    english = [FEE_EN, *blocks("Do not send Form I-140 with this form."), SIGN_EN]
    spanish = [
        FEE_ES,
        NEWS_ES,
        *blocks("No envíe el Formulario I-40 con este formulario."),
        SIGN_ES,
    ]
    assert (1, 2) in align(english, spanish)
