import datetime as dt

import pytest

from routils.dates import format_date, format_date_range, month_name, parse_date, time_to_words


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
