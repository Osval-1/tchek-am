"""Corrections written the way people talk, not as "3 25000"."""

from datetime import date

import pytest

from tchekam.reports.edit_intent import AMOUNT, DATE, PAYEE, SELLER, SUMMARY, interpret

TODAY = date(2026, 12, 12)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("the amount was 25 000", [(AMOUNT, "25000")]),
        ("I paid 30000 fcfa", [(AMOUNT, "30000")]),
        ("Le montant était de 150 000 FCFA", [(AMOUNT, "150 000")]),
        ("di money na 12000", [(AMOUNT, "12000")]),
        ("the seller's number is 677 12 34 56", [(SELLER, "+237677123456")]),
        ("c'est le 699001122", [(SELLER, "+237699001122")]),
        ("it happened on 12 March 2026", [(DATE, "12 March 2026")]),
        ("c'était le 20/11/2026", [(DATE, "20/11/2026")]),
        ("it was yesterday", [(DATE, "11/12/2026")]),
        ("hier soir", [(DATE, "11/12/2026")]),
        ("the name was Jean Dupont", [(PAYEE, "Jean Dupont")]),
        ("le nom est Marie Ngo, Paul Biya", [(PAYEE, "Marie Ngo, Paul Biya")]),
        (
            "summary: I paid for the phone but it was never delivered",
            [(SUMMARY, "I paid for the phone but it was never delivered")],
        ),
        ("remove the amount", [(AMOUNT, "-")]),
        ("pas de date", [(DATE, "-")]),
        ("no name", [(PAYEE, "-")]),
        (
            "the amount was 25 000 and the name was Jean Dupont",
            [(AMOUNT, "25000"), (PAYEE, "Jean Dupont")],
        ),
        (
            "seller is 677123456, I paid 40000 fcfa on 05/11/2026",
            [(SELLER, "+237677123456"), (DATE, "05/11/2026"), (AMOUNT, "40000")],
        ),
    ],
)
def test_reads_what_to_change(text, expected):
    assert interpret(text, TODAY) == expected


@pytest.mark.parametrize("text", ["hmm", "what?", "I'm not sure", "ok but", "cahier", "25000"])
def test_names_nothing_when_nothing_is_clear(text):
    assert interpret(text, TODAY) == []


def test_a_word_inside_another_word_is_not_a_date():
    assert interpret("mon cahier", TODAY) == []
