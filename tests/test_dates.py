import datetime as dt

import pytest

from routils.dates import (
    age,
    format_date,
    format_date_range,
    month_name,
    parse_date,
    parse_relative_date,
    parse_time,
    time_to_words,
)


def test_month_name():
    assert month_name(1) == "ianuarie"
    assert month_name(12) == "decembrie"
    with pytest.raises(ValueError):
        month_name(13)


def test_format_date():
    assert format_date(dt.date(2026, 3, 5)) == "5 martie 2026"
    assert format_date(dt.date(2026, 3, 5), weekday=True) == "joi, 5 martie 2026"
    assert format_date(dt.date(2026, 11, 28), weekday=True) == "sâmbătă, 28 noiembrie 2026"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("5 martie 2026", dt.date(2026, 3, 5)),
        ("05 Martie 2026", dt.date(2026, 3, 5)),
        ("joi, 5 martie 2026", dt.date(2026, 3, 5)),
        ("sâmbătă, 28 noiembrie 2026", dt.date(2026, 11, 28)),
        ("1 ian. 2027", dt.date(2027, 1, 1)),
        ("30 sept 2026", dt.date(2026, 9, 30)),
        ("5 mart. 2026", dt.date(2026, 3, 5)),
        ("1 febr 2026", dt.date(2026, 2, 1)),
        ("10 noiem. 2026", dt.date(2026, 11, 10)),
        ("10 nov 2026", dt.date(2026, 11, 10)),
        ("1 iul 2026", dt.date(2026, 7, 1)),
        ("1 iun 2026", dt.date(2026, 6, 1)),
        ("2026-03-05", dt.date(2026, 3, 5)),
        ("29 februarie 2028", dt.date(2028, 2, 29)),
        ("05.03.2026", dt.date(2026, 3, 5)),
        ("5/3/2026", dt.date(2026, 3, 5)),
    ],
)
def test_parse_date(text, expected):
    assert parse_date(text) == expected


@pytest.mark.parametrize("text", ["29 februarie 2027", "5 brumar 2026", "32.01.2026", "martie 2026", "5 ma 2026", "5 martiex 2026", "2026-3-5", "", None])
def test_parse_invalid(text):
    assert parse_date(text) is None


def test_roundtrip():
    day = dt.date(2026, 1, 1)
    for _ in range(366):
        assert parse_date(format_date(day, weekday=True)) == day
        day += dt.timedelta(days=1)


@pytest.mark.parametrize(
    ("hour", "minute", "expected"),
    [
        (0, 0, "ora zero fix"),
        (1, 1, "ora unu și un minut"),
        (2, 0, "ora două fix"),
        (12, 15, "ora douăsprezece și cincisprezece minute"),
        (14, 30, "ora paisprezece și treizeci de minute"),
        (21, 2, "ora douăzeci și unu și două minute"),
        (22, 10, "ora douăzeci și două și zece minute"),
        (11, 0, "ora unsprezece fix"),
        (23, 59, "ora douăzeci și trei și cincizeci și nouă de minute"),
    ],
)
def test_time_to_words(hour, minute, expected):
    assert time_to_words(dt.time(hour, minute)) == expected


def test_time_digits():
    assert time_to_words(dt.time(7, 0), words=False) == "ora 7 fix"
    assert time_to_words(dt.time(9, 20), words=False) == "ora 9 și 20 de minute"


def test_time_type_error():
    with pytest.raises(TypeError):
        time_to_words("14:30")


@pytest.mark.parametrize(
    "day, weekday, expected",
    [
        (dt.date(2026, 12, 1), False, "întâi decembrie 2026"),
        (dt.date(2026, 12, 1), True, "marți, întâi decembrie 2026"),
        (dt.date(2026, 12, 2), False, "2 decembrie 2026"),
        (dt.date(2027, 1, 1), False, "întâi ianuarie 2027"),
    ],
)
def test_format_date_first_as_word(day, weekday, expected):
    assert format_date(day, weekday=weekday, first_as_word=True) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("întâi decembrie 2026", dt.date(2026, 12, 1)),
        ("Întîi Mai 2027", dt.date(2027, 5, 1)),  # Moldovan spelling with î
        ("intai ian. 2027", dt.date(2027, 1, 1)),
        ("marți, întâi decembrie 2026", dt.date(2026, 12, 1)),
        ("întâia decembrie 2026", None),
    ],
)
def test_parse_date_intai(text, expected):
    assert parse_date(text) == expected


def test_format_parse_round_trip_first_as_word():
    day = dt.date(2026, 6, 1)
    assert parse_date(format_date(day, weekday=True, first_as_word=True)) == day


@pytest.mark.parametrize(
    ("start", "end", "text"),
    [
        (dt.date(2026, 12, 4), dt.date(2026, 12, 4), "4 decembrie 2026"),
        (dt.date(2026, 12, 1), dt.date(2026, 12, 5), "1–5 decembrie 2026"),
        (dt.date(2026, 11, 28), dt.date(2026, 12, 3), "28 noiembrie – 3 decembrie 2026"),
        (dt.date(2026, 12, 30), dt.date(2027, 1, 2), "30 decembrie 2026 – 2 ianuarie 2027"),
    ],
)
def test_format_date_range(start, end, text):
    assert format_date_range(start, end) == text


def test_format_date_range_separator_and_order():
    assert format_date_range(dt.date(2026, 7, 1), dt.date(2026, 7, 10), "-") == "1-10 iulie 2026"
    with pytest.raises(ValueError):
        format_date_range(dt.date(2026, 7, 10), dt.date(2026, 7, 1))


FRIDAY = dt.date(2026, 12, 4)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("azi", FRIDAY),
        ("Astăzi", FRIDAY),
        ("mâine", dt.date(2026, 12, 5)),
        ("maine", dt.date(2026, 12, 5)),
        ("poimâine", dt.date(2026, 12, 6)),
        ("ieri", dt.date(2026, 12, 3)),
        ("alaltăieri", dt.date(2026, 12, 2)),
        ("peste 3 zile", dt.date(2026, 12, 7)),
        ("în 2 săptămâni", dt.date(2026, 12, 18)),
        ("peste o săptămână", dt.date(2026, 12, 11)),
        ("acum 5 zile", dt.date(2026, 11, 29)),
        ("peste o lună", dt.date(2027, 1, 4)),
        ("acum 2 luni", dt.date(2026, 10, 4)),
        ("peste o zi", dt.date(2026, 12, 5)),
        ("luni", dt.date(2026, 12, 7)),
        ("vineri", dt.date(2026, 12, 11)),
        ("vinerea viitoare", dt.date(2026, 12, 11)),
        ("sâmbătă", dt.date(2026, 12, 5)),
        ("Duminica", dt.date(2026, 12, 6)),
        ("joi", dt.date(2026, 12, 10)),
        ("marțea viitoare", dt.date(2026, 12, 8)),
        ("25.12.2026", dt.date(2026, 12, 25)),
    ],
)
def test_parse_relative_date(text, expected):
    assert parse_relative_date(text, FRIDAY) == expected


def test_parse_relative_date_default_today_and_invalid():
    assert parse_relative_date("azi") == dt.date.today()
    assert parse_relative_date("peste multe zile", FRIDAY) is None
    assert parse_relative_date(None) is None


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("14:30", dt.time(14, 30)),
        ("9.05", dt.time(9, 5)),
        ("ora 9", dt.time(9, 0)),
        ("La ora 18:00", dt.time(18, 0)),
        ("8h15", dt.time(8, 15)),
        ("ora două fix", dt.time(2, 0)),
        ("ora unu fix", dt.time(1, 0)),
        ("nouă și jumătate", dt.time(9, 30)),
        ("ora 9 și un sfert", dt.time(9, 15)),
        ("zece fără un sfert", dt.time(9, 45)),
        ("ora douăsprezece fără zece", dt.time(11, 50)),
        ("unu fără cinci", dt.time(0, 55)),
        ("ora 9 și 5 minute", dt.time(9, 5)),
        ("ora douăzeci și unu și un minut", dt.time(21, 1)),
        ("ora douăzeci și trei și cincizeci și nouă de minute", dt.time(23, 59)),
    ],
)
def test_parse_time(text, expected):
    assert parse_time(text) == expected


@pytest.mark.parametrize("text", ["", "24:00", "12:60", "mâine", "zero fără zece", "ora ceva", "nouă și ceva", None])
def test_parse_time_invalid(text):
    assert parse_time(text) is None


def test_parse_time_round_trip():
    for hour in range(24):
        for minute in (0, 1, 5, 20, 21, 30, 59):
            value = dt.time(hour, minute)
            assert parse_time(time_to_words(value)) == value
            assert parse_time(time_to_words(value, words=False)) == value


@pytest.mark.parametrize(
    ("born", "on", "years"),
    [
        (dt.date(2016, 12, 10), dt.date(2026, 12, 4), 9),
        (dt.date(2016, 12, 4), dt.date(2026, 12, 4), 10),
        (dt.date(2020, 2, 29), dt.date(2025, 2, 28), 4),
        (dt.date(2020, 2, 29), dt.date(2025, 3, 1), 5),
        (dt.date(2026, 12, 4), dt.date(2026, 12, 4), 0),
    ],
)
def test_age(born, on, years):
    assert age(born, on) == years


def test_age_default_today_and_future_birth():
    assert age(dt.date(dt.date.today().year - 30, 1, 1)) == 30
    with pytest.raises(ValueError):
        age(dt.date(2027, 1, 1), dt.date(2026, 1, 1))
