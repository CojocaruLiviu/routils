import pytest

from routils.roman import century, from_roman, to_roman


@pytest.mark.parametrize(
    ("n", "text"),
    [(1, "I"), (4, "IV"), (9, "IX"), (14, "XIV"), (40, "XL"), (90, "XC"), (400, "CD"), (944, "CMXLIV"), (3999, "MMMCMXCIX")],
)
def test_to_roman(n, text):
    assert to_roman(n) == text
    assert from_roman(text) == n
    assert from_roman(text.lower()) == n


def test_round_trip():
    assert all(from_roman(to_roman(n)) == n for n in range(1, 4000))


@pytest.mark.parametrize("n", [0, 4000, -1])
def test_to_roman_range(n):
    with pytest.raises(ValueError):
        to_roman(n)


@pytest.mark.parametrize("n", [True, 1.0, "4"])
def test_to_roman_type(n):
    with pytest.raises(TypeError):
        to_roman(n)


@pytest.mark.parametrize("text", ["", "  ", "IIII", "VX", "IC", "MMMM", "ABC", None, 4])
def test_from_roman_invalid(text):
    assert from_roman(text) is None


@pytest.mark.parametrize(
    ("year", "text"),
    [
        (1, "secolul I"),
        (100, "secolul I"),
        (101, "secolul al II-lea"),
        (1600, "secolul al XVI-lea"),
        (1859, "secolul al XIX-lea"),
        (1918, "secolul al XX-lea"),
        (2000, "secolul al XX-lea"),
        (2001, "secolul al XXI-lea"),
    ],
)
def test_century(year, text):
    assert century(year) == text


def test_century_words():
    assert century(50, roman=False) == "primul secol"
    assert century(1859, roman=False) == "secolul al nouăsprezecelea"


def test_century_errors():
    with pytest.raises(ValueError):
        century(0)
    with pytest.raises(TypeError):
        century("1859")
