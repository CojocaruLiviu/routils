import pytest

from routils.postal import bucharest_sector, is_valid_postal_code, normalize_postal_code


@pytest.mark.parametrize(
    "value, expected",
    [
        ("400001", "400001"),
        ("RO-400 001", "400001"),
        ("010011", "010011"),
        ("MD-2001", "MD-2001"),
        ("md 2001", "MD-2001"),
        ("MD2068", "MD-2068"),
        ("3100", "MD-3100"),
    ],
)
def test_normalize(value, expected):
    assert normalize_postal_code(value) == expected
    assert is_valid_postal_code(value)


@pytest.mark.parametrize("value", ["MD-1001", "MD-8001", "40000", "4000011", "MD-20011", "ABCDEF", "", None])
def test_invalid(value):
    assert normalize_postal_code(value) is None
    assert not is_valid_postal_code(value)


def test_country_filter():
    assert is_valid_postal_code("400001", "RO")
    assert not is_valid_postal_code("400001", "MD")
    assert not is_valid_postal_code("MD-2001", "RO")


@pytest.mark.parametrize("value, sector", [("010011", 1), ("061344", 6), ("077190", None), ("400001", None), ("MD-2001", None)])
def test_bucharest_sector(value, sector):
    assert bucharest_sector(value) == sector
