from fractions import Fraction

import pytest

from routils.fraction import DENOMINATORS, fraction_to_words


@pytest.mark.parametrize(
    ("num", "den", "text"),
    [
        (1, 2, "o doime"),
        (1, 3, "o treime"),
        (2, 3, "două treimi"),
        (3, 4, "trei pătrimi"),
        (2, 4, "două pătrimi"),
        (4, 5, "patru cincimi"),
        (5, 6, "cinci șesimi"),
        (1, 7, "o șeptime"),
        (3, 8, "trei optimi"),
        (2, 9, "două noimi"),
        (7, 10, "șapte zecimi"),
        (20, 100, "douăzeci de sutimi"),
        (12, 100, "douăsprezece sutimi"),
        (1, 1000, "o miime"),
        (0, 3, "zero treimi"),
        (21, 10, "doi întregi și o zecime"),
        (4, 2, "doi întregi"),
        (5, 1, "cinci întregi"),
        (1, 1, "un întreg"),
        (-2, 3, "minus două treimi"),
    ],
)
def test_formal(num, den, text):
    assert fraction_to_words(num, den) == text


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (Fraction(1, 2), "o jumătate"),
        (Fraction(1, 4), "un sfert"),
        (Fraction(3, 4), "trei sferturi"),
        (Fraction(7, 4), "un întreg și trei sferturi"),
        (Fraction(5, 2), "doi întregi și o jumătate"),
        (Fraction(2), "doi întregi"),
        (Fraction(1, 3), "o treime"),
    ],
)
def test_common(value, text):
    assert fraction_to_words(value, common=True) == text


def test_fraction_is_reduced_by_python():
    assert fraction_to_words(Fraction(2, 4)) == "o doime"


def test_all_denominators_have_feminine_plural():
    assert all(fraction_to_words(2, den).startswith("două ") for den in DENOMINATORS if den > 2)


@pytest.mark.parametrize(("args", "error"), [((1, 11), ValueError), ((1, 0), ValueError), ((1.5, 2), TypeError), ((1, True), TypeError), ((Fraction(1, 2), 2), TypeError)])
def test_errors(args, error):
    with pytest.raises(error):
        fraction_to_words(*args)
