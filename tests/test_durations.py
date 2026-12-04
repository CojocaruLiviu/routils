import datetime as dt

import pytest

from routils.durations import format_duration, format_stay, parse_duration


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [
        (0, "0 secunde"),
        (1, "1 secundă"),
        (59, "59 de secunde"),
        (60, "1 minut"),
        (61, "1 minut și 1 secundă"),
        (3600, "1 oră"),
        (7500, "2 ore și 5 minute"),
        (86400 * 2 + 3600 * 20, "2 zile și 20 de ore"),
        (86400 + 3 * 3600 + 20 * 60 + 5, "1 zi, 3 ore, 20 de minute și 5 secunde"),
    ],
)
def test_digits(seconds, expected):
    assert format_duration(seconds) == expected


def test_words():
    assert format_duration(3 * 3600 + 60, words=True) == "trei ore și un minut"
    assert format_duration(2 * 86400 + 12 * 3600, words=True) == "două zile și douăsprezece ore"
    assert format_duration(0, words=True) == "zero secunde"


def test_timedelta():
    assert format_duration(dt.timedelta(hours=26, minutes=30)) == "1 zi, 2 ore și 30 de minute"
    assert format_duration(dt.timedelta(seconds=90.9)) == "1 minut și 30 de secunde"


def test_max_units():
    value = 86400 + 3 * 3600 + 20 * 60 + 5
    assert format_duration(value, max_units=1) == "1 zi"
    assert format_duration(value, max_units=2) == "1 zi și 3 ore"
    assert format_duration(3605, max_units=1) == "1 oră"


@pytest.mark.parametrize("value", [1.5, "60", True, None])
def test_type_error(value):
    with pytest.raises(TypeError):
        format_duration(value)


def test_value_errors():
    with pytest.raises(ValueError):
        format_duration(-1)
    with pytest.raises(ValueError):
        format_duration(dt.timedelta(seconds=-5))
    with pytest.raises(ValueError):
        format_duration(60, max_units=0)


@pytest.mark.parametrize(
    ("text", "seconds"),
    [
        ("2 ore și 5 minute", 7500),
        ("2 ore si 5 minute", 7500),
        ("o zi, 3 ore, 20 de minute și 5 secunde", 86400 + 3 * 3600 + 20 * 60 + 5),
        ("un minut", 60),
        ("O oră", 3600),
        ("59 de secunde", 59),
        ("1h30m", 5400),
        ("1h 30min", 5400),
        ("90 min", 5400),
        ("2 h 15 min.", 8100),
        ("3d", 3 * 86400),
        ("1:30", 5400),
        ("0:00:45", 45),
        ("26:00", 26 * 3600),
    ],
)
def test_parse_duration(text, seconds):
    assert parse_duration(text) == seconds


@pytest.mark.parametrize("text", ["", "ore", "2 ani", "2 ore xyz", "abc 2 ore", "1:60", "foo", None, 3600])
def test_parse_duration_invalid(text):
    assert parse_duration(text) is None


@pytest.mark.parametrize("seconds", [1, 59, 61, 3600, 7500, 90061, 2 * 86400 + 5])
def test_parse_duration_round_trip(seconds):
    assert parse_duration(format_duration(seconds)) == seconds


@pytest.mark.parametrize(
    ("start", "end", "text"),
    [
        (dt.date(2026, 12, 1), dt.date(2026, 12, 1), "1 zi"),
        (dt.date(2026, 12, 1), dt.date(2026, 12, 2), "2 zile / 1 noapte"),
        (dt.date(2026, 12, 1), dt.date(2026, 12, 5), "5 zile / 4 nopți"),
        (dt.date(2026, 12, 28), dt.date(2027, 1, 17), "21 de zile / 20 de nopți"),
    ],
)
def test_format_stay(start, end, text):
    assert format_stay(start, end) == text


def test_format_stay_words_and_order():
    assert format_stay(dt.date(2026, 7, 1), dt.date(2026, 7, 8), words=True) == "opt zile / șapte nopți"
    assert format_stay(dt.date(2026, 7, 1), dt.date(2026, 7, 1), words=True) == "o zi"
    with pytest.raises(ValueError):
        format_stay(dt.date(2026, 7, 2), dt.date(2026, 7, 1))


@pytest.mark.parametrize(
    ("seconds", "kwargs", "text"),
    [
        (0, {}, "0 s"),
        (45, {}, "45 s"),
        (7500, {}, "2 h 5 min"),
        (90061, {}, "1 z 1 h 1 min 1 s"),
        (90061, {"max_units": 2}, "1 z 1 h"),
        (5400, {}, "1 h 30 min"),
    ],
)
def test_format_duration_short(seconds, kwargs, text):
    assert format_duration(seconds, short=True, **kwargs) == text


def test_short_round_trips_through_parse_duration():
    for seconds in (45, 5400, 7500, 90061):
        assert parse_duration(format_duration(seconds, short=True)) == seconds


def test_short_and_words_conflict():
    with pytest.raises(ValueError):
        format_duration(60, words=True, short=True)
