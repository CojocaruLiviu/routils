from decimal import Decimal

import pytest

from routils.vat import VAT_RATES, add_vat, format_vat_code, split_gross, vat_amount, vat_breakdown, vat_rate


def test_rates():
    assert vat_rate("RO") == Decimal("21")
    assert vat_rate("ro", "reduced") == Decimal("11")
    assert vat_rate("MD") == Decimal("20")
    assert vat_rate("MD", "reduced") == Decimal("8")
    assert len(VAT_RATES) == 4


@pytest.mark.parametrize(("country", "kind"), [("BG", "standard"), ("RO", "super"), (None, "standard")])
def test_unknown_rate(country, kind):
    with pytest.raises(ValueError):
        vat_rate(country, kind)


@pytest.mark.parametrize(
    ("net", "rate", "vat", "gross"),
    [
        (100, 21, "21.00", "121.00"),
        ("0.05", 21, "0.01", "0.06"),
        ("10.004", 20, "2.00", "12.00"),
        ("19.99", "11", "2.20", "22.19"),
        (Decimal("1234.56"), Decimal("19"), "234.57", "1469.13"),
        (0, 21, "0.00", "0.00"),
    ],
)
def test_add_vat(net, rate, vat, gross):
    assert vat_amount(net, rate) == Decimal(vat)
    assert add_vat(net, rate) == Decimal(gross)


@pytest.mark.parametrize(
    ("gross", "rate", "net", "vat"),
    [
        ("121", 21, "100.00", "21.00"),
        ("100", 21, "82.64", "17.36"),
        ("12", 20, "10.00", "2.00"),
        ("0.01", 21, "0.01", "0.00"),
    ],
)
def test_split_gross(gross, rate, net, vat):
    n, v = split_gross(gross, rate)
    assert (n, v) == (Decimal(net), Decimal(vat))
    assert n + v == Decimal(gross).quantize(Decimal("0.01"))


@pytest.mark.parametrize("bad", [1.5, True, None])
def test_type_error(bad):
    with pytest.raises(TypeError):
        add_vat(bad, 21)


def test_vat_code():
    assert format_vat_code("14399840") == "RO14399840"
    assert format_vat_code("ro 1439 9840") == "RO14399840"
    with pytest.raises(ValueError):
        format_vat_code("14399841")


def test_vat_breakdown_groups_and_sorts():
    rows = vat_breakdown([("100", 11), ("200", "21"), ("50", Decimal("21.0")), ("10", 0), ("1.005", 11)])
    assert rows == [
        (Decimal("21"), Decimal("250.00"), Decimal("52.50")),
        (Decimal("11"), Decimal("101.01"), Decimal("11.11")),
        (Decimal("0"), Decimal("10.00"), Decimal("0.00")),
    ]


def test_vat_breakdown_per_line_differs_by_rounding():
    lines = [("0.07", 20)] * 10
    assert vat_breakdown(lines) == [(Decimal("20"), Decimal("0.70"), Decimal("0.14"))]
    assert vat_breakdown(lines, per_line=True) == [(Decimal("20"), Decimal("0.70"), Decimal("0.10"))]


def test_vat_breakdown_empty_and_types():
    assert vat_breakdown([]) == []
    with pytest.raises(TypeError):
        vat_breakdown([(1.5, 21)])
