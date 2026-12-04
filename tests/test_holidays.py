import datetime as dt

import pytest

from routils.holidays import holiday_name, holidays, holidays_between, is_holiday, next_holiday, orthodox_easter


@pytest.mark.parametrize(
    ("year", "expected"),
    [
        (2017, dt.date(2017, 4, 16)),
        (2018, dt.date(2018, 4, 8)),
        (2021, dt.date(2021, 5, 2)),
        (2023, dt.date(2023, 4, 16)),
        (2024, dt.date(2024, 5, 5)),
        (2025, dt.date(2025, 4, 20)),
        (2026, dt.date(2026, 4, 12)),
        (2027, dt.date(2027, 5, 2)),
        (2030, dt.date(2030, 4, 28)),
        (2100, dt.date(2100, 5, 2)),
    ],
)
def test_orthodox_easter(year, expected):
    assert orthodox_easter(year) == expected
    assert orthodox_easter(year).weekday() == 6


@pytest.mark.parametrize("year", [1582, 10000])
def test_easter_range(year):
    with pytest.raises(ValueError):
        orthodox_easter(year)


@pytest.mark.parametrize("year", [2026.0, "2026", True])
def test_easter_type(year):
    with pytest.raises(TypeError):
        orthodox_easter(year)


def test_romania_2026():
    days = holidays(2026, "RO")
    assert [d.isoformat() for d, _ in days] == [
        "2026-01-01", "2026-01-02", "2026-01-06", "2026-01-07", "2026-01-24",
        "2026-04-10", "2026-04-12", "2026-04-13", "2026-05-01", "2026-05-31",
        "2026-06-01", "2026-06-01", "2026-08-15", "2026-11-30", "2026-12-01",
        "2026-12-25", "2026-12-26",
    ]  # fmt: skip
    assert days == sorted(days)


def test_romania_rules_by_year():
    def names(year):
        return {name for _, name in holidays(year)}

    assert "Vinerea Mare" not in names(2017)
    assert "Vinerea Mare" in names(2018)
    assert "Boboteaza" not in names(2023)
    assert {"Boboteaza", "Sfântul Ioan Botezătorul"} <= names(2024)


def test_moldova_2027():
    assert [d.isoformat() for d, _ in holidays(2027, "md")] == [
        "2027-01-01", "2027-01-07", "2027-01-08", "2027-03-08", "2027-05-01",
        "2027-05-02", "2027-05-03", "2027-05-09", "2027-05-10", "2027-06-01",
        "2027-08-27", "2027-08-31", "2027-12-25",
    ]  # fmt: skip
    assert holiday_name(dt.date(2027, 5, 10), "MD") == "Paștele Blajinilor"


def test_holiday_name_and_is_holiday():
    assert holiday_name(dt.date(2026, 5, 31)) == "Rusaliile"
    assert holiday_name(dt.date(2026, 3, 8)) is None
    assert holiday_name(dt.date(2026, 3, 8), "MD") == "Ziua internațională a femeii"
    assert is_holiday(dt.date(2026, 12, 25), "MD")
    assert not is_holiday(dt.date(2026, 12, 26), "MD")
    assert not is_holiday(dt.date(2026, 7, 15))


def test_bad_country():
    with pytest.raises(ValueError):
        holidays(2026, "UA")


def test_old_year():
    with pytest.raises(ValueError):
        holidays(2016)


def test_year_type():
    with pytest.raises(TypeError):
        holidays("2026")  # type: ignore[arg-type]


def test_holidays_between():
    days = holidays_between(dt.date(2026, 4, 1), dt.date(2026, 6, 30))
    assert [d for d, _ in days] == [
        dt.date(2026, 4, 10), dt.date(2026, 4, 12), dt.date(2026, 4, 13), dt.date(2026, 5, 1),
        dt.date(2026, 5, 31), dt.date(2026, 6, 1), dt.date(2026, 6, 1),  # Rusalii and Ziua Copilului coincide
    ]
    assert holidays_between(dt.date(2026, 12, 25), dt.date(2026, 12, 25)) == [(dt.date(2026, 12, 25), "Crăciunul")]
    assert holidays_between(dt.date(2026, 7, 1), dt.date(2026, 7, 31)) == []
    assert len(holidays_between(dt.date(2025, 1, 1), dt.date(2027, 12, 31), "MD")) == sum(
        len(holidays(year, "MD")) for year in (2025, 2026, 2027)
    )


def test_holidays_between_order():
    with pytest.raises(ValueError):
        holidays_between(dt.date(2026, 2, 1), dt.date(2026, 1, 1))


@pytest.mark.parametrize(
    ("after", "country", "expected"),
    [
        (dt.date(2026, 12, 4), "RO", dt.date(2026, 12, 25)),
        (dt.date(2026, 12, 25), "RO", dt.date(2026, 12, 26)),
        (dt.date(2026, 12, 31), "RO", dt.date(2027, 1, 1)),
        (dt.date(2026, 12, 26), "MD", dt.date(2027, 1, 1)),
        (dt.date(2026, 11, 29), "RO", dt.date(2026, 11, 30)),
    ],
)
def test_next_holiday(after, country, expected):
    assert next_holiday(after, country)[0] == expected
