"""Durations written in Romanian: ``2 ore și 5 minute``, ``o zi, 3 ore și 20 de minute``.

Useful for travel times, trip lengths and countdowns. Units are days, hours,
minutes and seconds; zero parts are left out.
"""

import datetime as _dt

from routils.plural import count_noun

# (seconds, singular, plural, gender)
_UNITS = [
    (86400, "zi", "zile", "f"),
    (3600, "oră", "ore", "f"),
    (60, "minut", "minute", "n"),
    (1, "secundă", "secunde", "f"),
]


def _join(parts: list[str]) -> str:
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + " și " + parts[-1]


def format_duration(value: int | _dt.timedelta, words: bool = False, max_units: int | None = None) -> str:
    """Spell a duration given in seconds or as a :class:`~datetime.timedelta`.

    Counts are written in digits by default, in words with ``words=True``.
    ``max_units`` keeps only the largest non-zero units, rounding the rest down.

    >>> format_duration(7500)
    '2 ore și 5 minute'
    >>> format_duration(_dt.timedelta(days=1, hours=3, minutes=20), words=True)
    'o zi, trei ore și douăzeci de minute'
    >>> format_duration(90061, max_units=2)
    '1 zi și 1 oră'
    """
    if isinstance(value, _dt.timedelta):
        seconds = int(value.total_seconds())
    elif isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("expected an int number of seconds or a timedelta")
    else:
        seconds = value
    if seconds < 0:
        raise ValueError("duration must not be negative")
    if max_units is not None and max_units < 1:
        raise ValueError("max_units must be at least 1")
    parts = []
    for size, singular, plural, gender in _UNITS:
        count, seconds = divmod(seconds, size)
        if count:
            parts.append(count_noun(count, singular, plural, gender, digits=not words))
    if max_units is not None:
        parts = parts[:max_units]
    if not parts:
        return "zero secunde" if words else "0 secunde"
    return _join(parts)
