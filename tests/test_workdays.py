import datetime as dt

import pytest

from routils.workdays import (
    add_working_days,
    is_working_day,
    next_working_day,
    working_days_between,
    working_days_in_month,
)


@pytest.mark.parametrize(
    ("day", "country", "expected"),
    [
        (dt.date(2026, 12, 2), "RO", True),  # Wednesday
        (dt.date(2026, 12, 5), "RO", False),  # Saturday
        (dt.date(2026, 12, 6), "MD", False),  # Sunday
        (dt.date(2026, 1, 7), "RO", False),  # Sfântul Ioan (since 2024)
        (dt.date(2026, 1, 8), "MD", False),  # Crăciunul pe stil vechi
        (dt.date(2026, 1, 8), "RO", True),
        (dt.date(2026, 4, 20), "MD", False),  # Paștele Blajinilor
    ],
)
def test_is_working_day(day, country, expected):
    assert is_working_day(day, country) is expected


def test_add_forward_and_back():
    friday = dt.date(2026, 11, 27)
    assert add_working_days(friday, 1) == dt.date(2026, 12, 2)  # 30 Nov and 1 Dec are holidays
    assert add_working_days(friday, 1, "MD") == dt.date(2026, 11, 30)
    assert add_working_days(dt.date(2026, 12, 2), -1) == friday
    assert add_working_days(friday, 5, "MD") == dt.date(2026, 12, 4)


def test_add_zero_keeps_the_day_even_on_a_holiday():
    assert add_working_days(dt.date(2026, 12, 25), 0) == dt.date(2026, 12, 25)


def test_add_across_new_year():
    assert add_working_days(dt.date(2026, 12, 31), 1) == dt.date(2027, 1, 4)
    assert add_working_days(dt.date(2026, 12, 31), 1, "MD") == dt.date(2027, 1, 4)
    assert add_working_days(dt.date(2027, 1, 4), 1, "MD") == dt.date(2027, 1, 5)


@pytest.mark.parametrize("days", [1.0, "1", True])
def test_add_type(days):
    with pytest.raises(TypeError):
        add_working_days(dt.date(2026, 1, 5), days)


def test_next_working_day():
    assert next_working_day(dt.date(2026, 12, 24)) == dt.date(2026, 12, 28)
    assert next_working_day(dt.date(2026, 12, 24), "MD") == dt.date(2026, 12, 28)
    assert next_working_day(dt.date(2026, 12, 2)) == dt.date(2026, 12, 3)


def test_between():
    assert working_days_between(dt.date(2026, 12, 2), dt.date(2026, 12, 2)) == 1
    assert working_days_between(dt.date(2026, 12, 5), dt.date(2026, 12, 6)) == 0
    assert working_days_between(dt.date(2026, 1, 1), dt.date(2026, 12, 31)) == 250
    assert working_days_between(dt.date(2026, 1, 1), dt.date(2026, 12, 31), "MD") == 251


def test_between_reversed():
    with pytest.raises(ValueError):
        working_days_between(dt.date(2026, 12, 2), dt.date(2026, 12, 1))


def test_working_days_in_month_2026():
    ro = [working_days_in_month(2026, month) for month in range(1, 13)]
    md = [working_days_in_month(2026, month, "MD") for month in range(1, 13)]
    assert ro == [18, 20, 22, 20, 20, 21, 23, 21, 22, 22, 20, 21]
    assert md == [19, 20, 22, 20, 20, 21, 23, 19, 22, 22, 21, 22]
    assert sum(ro) == 250


@pytest.mark.parametrize("month", [0, 13])
def test_working_days_in_month_invalid(month):
    with pytest.raises(ValueError):
        working_days_in_month(2026, month)
