import pytest

from routils.plates import format_plate, is_valid_plate, plate_country, plate_county


@pytest.mark.parametrize(
    "value, country",
    [
        ("CJ 12 ABC", "RO"),
        ("cj12abc", "RO"),
        ("B 123 XYZ", "RO"),
        ("B-07-MAR", "RO"),
        ("IS 01 RAZ", "RO"),
        ("ABC 123", "MD"),
        ("rzx-757", "MD"),
    ],
)
def test_country(value, country):
    assert plate_country(value) == country
    assert is_valid_plate(value)
    assert is_valid_plate(value, country)


@pytest.mark.parametrize(
    "value",
    [
        "CJ 123 ABC",  # 3 digits only for București
        "XX 12 ABC",  # unknown county
        "CJ 12 IAB",  # starts with I
        "CJ 12 OAB",  # starts with O
        "CJ 12 AQB",  # contains Q
        "CJ 1 ABC",
        "AB 1234",
        "",
        None,
    ],
)
def test_invalid(value):
    assert plate_country(value) is None
    assert not is_valid_plate(value)


def test_country_filter():
    assert not is_valid_plate("ABC 123", "RO")
    assert not is_valid_plate("CJ 12 ABC", "MD")


def test_format():
    assert format_plate("cj12abc") == "CJ 12 ABC"
    assert format_plate("b-123-xyz") == "B 123 XYZ"
    assert format_plate("abc123") == "ABC 123"
    with pytest.raises(ValueError):
        format_plate("CJ 123 ABC")


@pytest.mark.parametrize("value, county", [("CJ 12 ABC", "Cluj"), ("B 123 XYZ", "București"), ("ABC 123", None)])
def test_county(value, county):
    assert plate_county(value) == county
