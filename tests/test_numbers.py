from decimal import Decimal

import pytest

from routils.numbers import GENDERS, decimal_to_words, needs_de, number_to_words, percent_to_words, words_to_number


@pytest.mark.parametrize(
    "n, words",
    [
        (0, "zero"),
        (1, "unu"),
        (2, "doi"),
        (10, "zece"),
        (11, "unsprezece"),
        (12, "doisprezece"),
        (14, "paisprezece"),
        (16, "șaisprezece"),
        (19, "nouăsprezece"),
        (20, "douăzeci"),
        (21, "douăzeci și unu"),
        (22, "douăzeci și doi"),
        (60, "șaizeci"),
        (99, "nouăzeci și nouă"),
        (100, "o sută"),
        (101, "o sută unu"),
        (200, "două sute"),
        (999, "nouă sute nouăzeci și nouă"),
        (1000, "o mie"),
        (1001, "o mie unu"),
        (1234, "o mie două sute treizeci și patru"),
        (2000, "două mii"),
        (12000, "douăsprezece mii"),
        (20000, "douăzeci de mii"),
        (21000, "douăzeci și una de mii"),
        (100000, "o sută de mii"),
        (1000000, "un milion"),
        (2000000, "două milioane"),
        (21000000, "douăzeci și unu de milioane"),
        (1000000000, "un miliard"),
        (3500000000, "trei miliarde cinci sute de milioane"),
    ],
)
def test_masculine(n, words):
    assert number_to_words(n) == words


@pytest.mark.parametrize("n, words", [(1, "una"), (2, "două"), (12, "douăsprezece"), (22, "douăzeci și două"), (31, "treizeci și una")])
def test_feminine(n, words):
    assert number_to_words(n, gender="f") == words


@pytest.mark.parametrize("n, words", [(1, "unu"), (2, "două"), (21, "douăzeci și unu")])
def test_neuter(n, words):
    assert number_to_words(n, gender="n") == words


def test_negative():
    assert number_to_words(-5) == "minus cinci"


@pytest.mark.parametrize("n, expected", [(0, False), (1, False), (19, False), (20, True), (100, True), (105, False), (120, True), (1000, True)])
def test_needs_de(n, expected):
    assert needs_de(n) is expected


@pytest.mark.parametrize("bad", [1.5, "3", None, True])
def test_rejects_non_int(bad):
    with pytest.raises(TypeError):
        number_to_words(bad)


def test_rejects_bad_gender_and_range():
    with pytest.raises(ValueError):
        number_to_words(3, gender="x")
    with pytest.raises(ValueError):
        number_to_words(10**12)


@pytest.mark.parametrize(
    ("value", "words"),
    [
        (7, "șapte"),
        ("3,14", "trei virgulă paisprezece"),
        ("3.14", "trei virgulă paisprezece"),
        ("0,05", "zero virgulă zero cinci"),
        ("2,50", "doi virgulă cincizeci"),
        ("3,141", "trei virgulă o sută patruzeci și unu"),
        ("10,0", "zece virgulă zero"),
        (Decimal("-1.5"), "minus unu virgulă cinci"),
        (Decimal("1E+2"), "o sută"),
        ("1.234,5", "o mie două sute treizeci și patru virgulă cinci"),
    ],
)
def test_decimal_to_words(value, words):
    assert decimal_to_words(value) == words


def test_decimal_to_words_gender():
    assert decimal_to_words("2,2", gender="f") == "două virgulă doi"


@pytest.mark.parametrize("value", ["abc", "", "1,2,3", "1.2.3", Decimal("NaN"), Decimal("Infinity")])
def test_decimal_to_words_invalid(value):
    with pytest.raises(ValueError):
        decimal_to_words(value)


@pytest.mark.parametrize("value", [1.5, True, None])
def test_decimal_to_words_type(value):
    with pytest.raises(TypeError):
        decimal_to_words(value)


@pytest.mark.parametrize(
    ("value", "words"),
    [(19, "nouăsprezece la sută"), ("20%", "douăzeci la sută"), (" 2,5 % ", "doi virgulă cinci la sută"), ("100", "o sută la sută")],
)
def test_percent_to_words(value, words):
    assert percent_to_words(value) == words


@pytest.mark.parametrize(
    ("text", "n"),
    [
        ("zero", 0),
        ("unu", 1),
        ("o", 1),
        ("douăsprezece", 12),
        ("paisprezece", 14),
        ("douăzeci și unu", 21),
        ("douazeci si una", 21),
        ("o sută", 100),
        ("o sută unu", 101),
        ("nouă sute nouăzeci și nouă", 999),
        ("o mie", 1000),
        ("două mii", 2000),
        ("douăzeci și două de mii", 22000),
        ("o sută de mii", 100000),
        ("un milion două sute de mii trei", 1200003),
        ("două miliarde", 2 * 10**9),
        ("MINUS Șapte", -7),
        ("o mie două sute treizeci și patru", 1234),
    ],
)
def test_words_to_number(text, n):
    assert words_to_number(text) == n


@pytest.mark.parametrize("n", [*range(0, 1200), 1999, 21000, 100001, 999999, 1000000, 22222222, 987654321012])
def test_words_to_number_round_trip(n):
    for gender in GENDERS:
        assert words_to_number(number_to_words(n, gender)) == n


@pytest.mark.parametrize("text", ["", "minus", "și", "lei", "o mie o mie", "un milion un miliard", "cinci banane", None])
def test_words_to_number_invalid(text):
    assert words_to_number(text) is None
