import pytest

from routils.counties import COUNTIES
from routils.postal import bucharest_sector, is_valid_postal_code, normalize_postal_code, postal_county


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


@pytest.mark.parametrize(
    ("code", "county"),
    [
        ("400001", "Cluj"),
        ("RO-300011", "Timiș"),
        ("700259", "Iași"),
        ("900178", "Constanța"),
        ("550003", "Sibiu"),
        ("010011", "București"),
        ("060042", "București"),
        ("077190", "Ilfov"),
        ("080001", "Giurgiu"),
        ("920031", "Ialomița"),
        ("999999", None),
        ("MD-2001", None),
        ("abc", None),
    ],
)
def test_postal_county(code, county):
    assert postal_county(code) == county


def test_every_county_has_a_postal_prefix():
    from routils.postal import _RO_PREFIX

    assert sorted(_RO_PREFIX.values()) == sorted(plate for _, plate, _ in COUNTIES if plate != "B")
