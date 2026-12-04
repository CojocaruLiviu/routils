import datetime as dt

import pytest

from routils.cnp import cnp_age, cnp_birth_date, cnp_check_digit, cnp_county, cnp_sex, is_valid_cnp, make_cnp


@pytest.mark.parametrize("value", ["1800101221144", "2960229400011", "5011231700121", "7000229700016"])
def test_valid(value):
    assert is_valid_cnp(value)


@pytest.mark.parametrize(
    "value",
    [
        "1800101221145",  # wrong check digit
        "1970229400011",  # 29 Feb 1997 does not exist
        "1801301221144",  # month 13
        "1800101991144",  # county 99
        "0800101221144",  # sex digit 0
        "180010122114",
        None,
    ],
)
def test_invalid(value):
    assert not is_valid_cnp(value)


def test_check_digit_remainder_ten_becomes_one():
    # find a prefix whose weighted sum is 10 mod 11 and make sure it maps to 1
    prefix = next(f"1800101{n:05d}" for n in range(100000)
                  if sum(int(d) * int(w) for d, w in zip(f"1800101{n:05d}", "279146358279", strict=True)) % 11 == 10)
    assert cnp_check_digit(prefix) == 1


def test_birth_date():
    assert cnp_birth_date("1800101221144") == dt.date(1980, 1, 1)
    assert cnp_birth_date("5011231700121") == dt.date(2001, 12, 31)
    assert cnp_birth_date("7000229700016") is None


@pytest.mark.parametrize("bad", ["12345678901", "1234567890123", "12345678901a"])
def test_check_digit_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        cnp_check_digit(bad)


def test_resident_with_impossible_date():
    # 7/8/9 = foreign residents: the century is unknown, but 31 February is never valid
    body = "7000231400001"[:12]
    assert not is_valid_cnp(body + str(cnp_check_digit(body)))


def test_cnp_sex():
    assert cnp_sex("1800101221144") == "M"
    assert cnp_sex("2960229460013") == "F"
    assert cnp_sex(make_cnp(dt.date(2005, 6, 1), "F")) == "F"
    assert cnp_sex("1800101221145") is None


def test_cnp_sex_foreigner():
    first12 = "980010122114"
    assert cnp_sex(first12 + str(cnp_check_digit(first12))) is None


@pytest.mark.parametrize(
    ("on", "age"),
    [(dt.date(2026, 2, 28), 29), (dt.date(2026, 3, 1), 30), (dt.date(2024, 2, 29), 28), (dt.date(2024, 2, 28), 27)],
)
def test_cnp_age_leap_day(on, age):
    assert cnp_age("2960229460013", on=on) == age


def test_cnp_age_default_today_and_unknown():
    assert cnp_age("1800101221144") == dt.date.today().year - 1980  # born on 1 January
    assert cnp_age("bad") is None
    first12 = "780010122114"
    assert cnp_age(first12 + str(cnp_check_digit(first12))) is None


@pytest.mark.parametrize(
    ("born", "sex", "first"), [(dt.date(1899, 5, 5), "M", "3"), (dt.date(1950, 5, 5), "F", "2"), (dt.date(2010, 5, 5), "M", "5"), (dt.date(2099, 12, 31), "F", "6")]
)
def test_make_cnp(born, sex, first):
    cnp = make_cnp(born, sex, county=12, serial=999)
    assert cnp[0] == first and is_valid_cnp(cnp)
    assert cnp_birth_date(cnp) == born and cnp_sex(cnp) == sex and cnp_county(cnp) == "Cluj"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"sex": "X"},
        {"born": dt.date(1799, 1, 1)},
        {"born": dt.date(2100, 1, 1)},
        {"county": 53},
        {"county": 0},
        {"serial": 0},
        {"serial": 1000},
    ],
)
def test_make_cnp_errors(kwargs):
    args = {"born": dt.date(1990, 1, 1), "sex": "M"} | kwargs
    with pytest.raises(ValueError):
        make_cnp(**args)


def test_make_cnp_county_70():
    assert cnp_county(make_cnp(dt.date(1990, 1, 1), "M", county=70)) == "fără județ"


def test_cnp_age_before_birth():
    assert cnp_age("2960229460013", on=dt.date(1990, 1, 1)) is None
