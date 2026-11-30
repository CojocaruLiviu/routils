import datetime as dt

import pytest

from routils.durations import format_duration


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
