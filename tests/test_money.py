from decimal import Decimal

import pytest

from routils.money import amount_in_full, amount_to_words, count_noun, format_amount, parse_amount, split_amount


@pytest.mark.parametrize(
    "amount, words",
    [
        (0, "zero lei"),
        (1, "un leu"),
        (2, "doi lei"),
        (19, "nouăsprezece lei"),
        (20, "douăzeci de lei"),
        (101, "o sută unu lei"),
        ("123.50", "o sută douăzeci și trei de lei și cincizeci de bani"),
        (Decimal("2.01"), "doi lei și un ban"),
        ("0.05", "cinci bani"),
        (1000000, "un milion de lei"),
        ("1250.99", "o mie două sute cincizeci de lei și nouăzeci și nouă de bani"),
    ],
)
def test_ron(amount, words):
    assert amount_to_words(amount) == words


def test_mdl_same_nouns_as_ron():
    assert amount_to_words(22, "MDL") == "douăzeci și doi de lei"


@pytest.mark.parametrize(
    "amount, words",
    [(1, "un euro"), (99, "nouăzeci și nouă de euro"), ("10.01", "zece euro și un eurocent"), ("3.02", "trei euro și doi eurocenți")],
)
def test_eur(amount, words):
    assert amount_to_words(amount, "eur") == words


def test_rounding_and_float():
    assert amount_to_words(0.1 + 0.2) == "treizeci de bani"
    assert amount_to_words("4.999") == "cinci lei"


def test_show_zero_cents():
    assert amount_to_words(7, show_zero_cents=True) == "șapte lei și zero bani"


def test_negative():
    assert amount_to_words(-3) == "minus trei lei"


def test_count_noun_feminine():
    assert count_noun(1, "carte", "cărți", "f") == "o carte"
    assert count_noun(2, "carte", "cărți", "f") == "două cărți"


def test_errors():
    with pytest.raises(ValueError):
        amount_to_words(1, "JPY")
    with pytest.raises(TypeError):
        amount_to_words(True)


@pytest.mark.parametrize(
    ("amount", "kwargs", "expected"),
    [
        (0, {}, "0,00"),
        ("999.995", {}, "1.000,00"),
        ("1234567.5", {}, "1.234.567,50"),
        (Decimal("-0.5"), {}, "-0,50"),
        (-1500, {"currency": "mdl", "decimals": 0}, "-1.500 MDL"),
        ("12.3456", {"decimals": 3}, "12,346"),
    ],
)
def test_format_amount(amount, kwargs, expected):
    assert format_amount(amount, **kwargs) == expected


def test_format_amount_errors():
    with pytest.raises(TypeError):
        format_amount(1.5)
    with pytest.raises(ValueError):
        format_amount(1, decimals=-1)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1.234,56", "1234.56"),
        ("1 234,56 lei", "1234.56"),
        ("1,234.56", "1234.56"),
        ("1234.56", "1234.56"),
        ("1234,5", "1234.5"),
        ("1.500", "1500"),
        ("1.234.567", "1234567"),
        ("-12,00 EUR", "-12.00"),
        ("100", "100"),
    ],
)
def test_parse_amount(text, expected):
    assert parse_amount(text) == Decimal(expected)


@pytest.mark.parametrize("text", ["", "abc", "1,2.3,4", "1.2.3,4.5", "12 lei 5", None, "1.23.4", "12.34,5", "1,2345.6"])
def test_parse_amount_invalid(text):
    assert parse_amount(text) is None


def test_round_trip():
    for value in ["0.01", "12.50", "1234567.89", "-42.00"]:
        assert parse_amount(format_amount(value, "RON")) == Decimal(value)


def test_parse_amount_no_break_space():
    assert parse_amount("1 234,56 lei") == Decimal("1234.56")


def test_amount_in_full():
    assert amount_in_full("0.5") == "0,50 RON (cincizeci de bani)"
    assert amount_in_full(1, "EUR", capitalize=True) == "1,00 EUR (Un euro)"
    assert amount_in_full("-2", "MDL") == "-2,00 MDL (minus doi lei)"
    assert amount_in_full(Decimal("21000"), capitalize=True) == "21.000,00 RON (Douăzeci și una de mii de lei)"


def test_amount_in_full_errors():
    with pytest.raises(ValueError):
        amount_in_full(1, "JPY")
    with pytest.raises(TypeError):
        amount_in_full(1.5)


@pytest.mark.parametrize("text", ["12,", "12.", "-"])
def test_parse_amount_dangling_separator(text):
    assert parse_amount(text) is None


@pytest.mark.parametrize(
    "amount, currency, words",
    [
        (1, "USD", "un dolar"),
        (2, "usd", "doi dolari"),
        ("20.01", "USD", "douăzeci de dolari și un cent"),
        ("0.02", "USD", "doi cenți"),
        (1, "UAH", "o grivnă"),
        (2, "UAH", "două grivne"),
        ("22.22", "UAH", "douăzeci și două de grivne și douăzeci și două de copeici"),
        ("0.01", "UAH", "o copeică"),
    ],
)
def test_usd_uah(amount, currency, words):
    assert amount_to_words(amount, currency) == words


@pytest.mark.parametrize("text", ["1.234,56 USD", "1.234,56$", "1234.56 uah", "1 234,56 ₴"])
def test_parse_new_suffixes(text):
    assert parse_amount(text) == Decimal("1234.56")


@pytest.mark.parametrize(
    "amount, currency, words",
    [
        (1, "GBP", "o liră sterlină"),
        (2, "GBP", "două lire sterline"),
        ("20.01", "GBP", "douăzeci de lire sterline și un penny"),
        ("0.05", "gbp", "cinci pence"),
        (1, "CHF", "un franc elvețian"),
        ("21.20", "CHF", "douăzeci și unu de franci elvețieni și douăzeci de centimi"),
        ("3.01", "chf", "trei franci elvețieni și un centim"),
    ],
)
def test_gbp_chf(amount, currency, words):
    assert amount_to_words(amount, currency) == words


@pytest.mark.parametrize("text", ["12,50 £", "12.50 GBP", "12,50 chf"])
def test_parse_gbp_chf_suffix(text):
    assert parse_amount(text) == Decimal("12.50")


@pytest.mark.parametrize(
    ("total", "parts", "expected"),
    [
        ("100", 3, ["33.34", "33.33", "33.33"]),
        ("100", 4, ["25.00", "25.00", "25.00", "25.00"]),
        (1, 1, ["1.00"]),
        ("0.05", 3, ["0.02", "0.02", "0.01"]),
        ("0.01", 3, ["0.01", "0.00", "0.00"]),
        (Decimal("1234.567"), 2, ["617.29", "617.28"]),
        ("-10", 3, ["-3.34", "-3.33", "-3.33"]),
    ],
)
def test_split_amount(total, parts, expected):
    result = split_amount(total, parts)
    assert [str(x) for x in result] == expected
    assert sum(result) == Decimal(total).quantize(Decimal("0.01"), rounding="ROUND_HALF_UP")


def test_split_amount_last_takes_rest():
    assert [str(x) for x in split_amount("1000", 6, last_takes_rest=True)] == ["166.66"] * 5 + ["166.70"]


@pytest.mark.parametrize(("args", "error"), [(("100", 0), ValueError), (("100", 1.5), TypeError), (("100", True), TypeError), ((1.5, 2), TypeError)])
def test_split_amount_errors(args, error):
    with pytest.raises(error):
        split_amount(*args)
