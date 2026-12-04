"""Durations written in Romanian: ``2 ore și 5 minute``, ``o zi, 3 ore și 20 de minute``.

Useful for travel times, trip lengths and countdowns. Units are days, hours,
minutes and seconds; zero parts are left out.
"""

import datetime as _dt
import re

from routils.diacritics import strip_diacritics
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


_SHORT = {"zi": "z", "oră": "h", "minut": "min", "secundă": "s"}


def format_duration(
    value: int | _dt.timedelta, words: bool = False, max_units: int | None = None, short: bool = False
) -> str:
    """Spell a duration given in seconds or as a :class:`~datetime.timedelta`.

    Counts are written in digits by default, in words with ``words=True``.
    ``max_units`` keeps only the largest non-zero units, rounding the rest down.
    ``short=True`` gives the compact form used in timetables: ``2 h 5 min``.

    >>> format_duration(7500)
    '2 ore și 5 minute'
    >>> format_duration(_dt.timedelta(days=1, hours=3, minutes=20), words=True)
    'o zi, trei ore și douăzeci de minute'
    >>> format_duration(90061, max_units=2)
    '1 zi și 1 oră'
    >>> format_duration(7500, short=True)
    '2 h 5 min'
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
    if short and words:
        raise ValueError("short and words cannot be combined")
    parts = []
    for size, singular, plural, gender in _UNITS:
        count, seconds = divmod(seconds, size)
        if count and short:
            parts.append(f"{count} {_SHORT[singular]}")
        elif count:
            parts.append(count_noun(count, singular, plural, gender, digits=not words))
    if max_units is not None:
        parts = parts[:max_units]
    if not parts:
        return "0 s" if short else "zero secunde" if words else "0 secunde"
    return " ".join(parts) if short else _join(parts)


_UNIT_WORDS = {
    "zi": 86400, "zile": 86400, "z": 86400, "d": 86400,
    "ora": 3600, "ore": 3600, "h": 3600, "hr": 3600,
    "minut": 60, "minute": 60, "min": 60, "m": 60,
    "secunda": 1, "secunde": 1, "sec": 1, "s": 1,
}
_PART = re.compile(r"(\d+|(?<![a-z])(?:o|un|una)(?=\s))\s*(?:de\s+)?([a-z]+)\.?")
_FILLER = re.compile(r"[\s,]+|\bsi\b")
_CLOCK = re.compile(r"(\d+):([0-5]\d)(?::([0-5]\d))?")


def parse_duration(text: str) -> int | None:
    """Read a duration back into seconds; None if the text is not a duration.

    Accepts what :func:`format_duration` writes (``2 ore și 5 minute``,
    ``o zi``), short forms (``1h30m``, ``90 min``, ``2 h 15 min``) and clock
    style ``H:MM`` or ``H:MM:SS``. Diacritics are optional.

    >>> parse_duration("2 ore și 5 minute")
    7500
    >>> parse_duration("1h30m")
    5400
    >>> parse_duration("o zi, 3 ore")
    97200
    >>> parse_duration("1:05:30")
    3930
    """
    if not isinstance(text, str):
        return None
    s = strip_diacritics(text).lower().strip()
    clock = _CLOCK.fullmatch(s)
    if clock:
        hours, minutes, seconds = clock.groups()
        return int(hours) * 3600 + int(minutes) * 60 + int(seconds or 0)
    total, pos, found = 0, 0, False
    for match in _PART.finditer(s):
        if _FILLER.sub("", s[pos : match.start()]):
            return None
        count, unit = match.groups()
        size = _UNIT_WORDS.get(unit)
        if size is None:
            return None
        total += (1 if count in ("o", "un", "una") else int(count)) * size
        pos, found = match.end(), True
    if not found or _FILLER.sub("", s[pos:]):
        return None
    return total


def format_stay(start: _dt.date, end: _dt.date, words: bool = False) -> str:
    """Describe a trip from ``start`` to ``end`` the way tour offers do: ``5 zile / 4 nopți``.

    Both the departure and the return day count as days; a same-day trip is
    just ``1 zi``.

    >>> import datetime as dt
    >>> format_stay(dt.date(2026, 12, 1), dt.date(2026, 12, 5))
    '5 zile / 4 nopți'
    >>> format_stay(dt.date(2026, 12, 1), dt.date(2026, 12, 2), words=True)
    'două zile / o noapte'
    """
    nights = (end - start).days
    if nights < 0:
        raise ValueError("end must not be before start")
    days = count_noun(nights + 1, "zi", "zile", "f", digits=not words)
    if not nights:
        return days
    return f"{days} / {count_noun(nights, 'noapte', 'nopți', 'f', digits=not words)}"
