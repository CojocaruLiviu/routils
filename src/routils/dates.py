"""Dates and times written in Romanian: ``5 martie 2026``, ``joi, 5 martie 2026``, ``ora două fix``.

Parsing accepts full or abbreviated month names (``ian``, ``feb.``, ``mart.``,
``sept``) -- any prefix of at least three letters -- with or without diacritics
and in any letter case, as well as numeric dates in the usual ``DD.MM.YYYY``
form and ISO ``YYYY-MM-DD``.
"""

import datetime as _dt
import re

from routils.diacritics import strip_diacritics
from routils.numbers import number_to_words
from routils.plural import count_noun

MONTHS = [
    "ianuarie", "februarie", "martie", "aprilie", "mai", "iunie",
    "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie",
]
WEEKDAYS = ["luni", "marți", "miercuri", "joi", "vineri", "sâmbătă", "duminică"]

# Abbreviations that are not prefixes of the Romanian month name.
_ABBREV = {"nov": 11}
_TEXT_RE = re.compile(r"^(?:[a-z]+,?\s+)?(\d{1,2}|intai|intii)\s+([a-z]+)\.?\s+(\d{4})$")
_NUM_RE = re.compile(r"^(\d{1,2})[./-](\d{1,2})[./-](\d{4})$")
_ISO_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


def month_name(month: int) -> str:
    """Return the Romanian name of ``month`` (1-12), lowercase."""
    if not 1 <= month <= 12:
        raise ValueError("month must be between 1 and 12")
    return MONTHS[month - 1]


def format_date(value: _dt.date, weekday: bool = False, first_as_word: bool = False) -> str:
    """Format a date as ``5 martie 2026`` (``joi, 5 martie 2026`` with ``weekday=True``).

    With ``first_as_word=True`` the first day of a month is written the way it
    is read, ``întâi decembrie 2026`` (as on invitations and in official texts).

    >>> import datetime
    >>> format_date(datetime.date(2026, 3, 5), weekday=True)
    'joi, 5 martie 2026'
    >>> format_date(datetime.date(2026, 12, 1), first_as_word=True)
    'întâi decembrie 2026'
    """
    day = "întâi" if first_as_word and value.day == 1 else str(value.day)
    text = f"{day} {MONTHS[value.month - 1]} {value.year}"
    if weekday:
        text = f"{WEEKDAYS[value.weekday()]}, {text}"
    return text


def _month_number(word: str) -> int | None:
    if len(word) >= 3:
        # Three-letter prefixes are already unique (mar/mai, iun/iul).
        for i, name in enumerate(MONTHS, 1):
            if name.startswith(word):
                return i
    return _ABBREV.get(word)


def parse_date(value: str) -> _dt.date | None:
    """Parse a Romanian date such as ``5 martie 2026`` or ``05.03.2026``; return None if invalid.

    >>> parse_date("5 mart. 2026")
    datetime.date(2026, 3, 5)
    >>> parse_date("2026-03-05")
    datetime.date(2026, 3, 5)
    >>> parse_date("întâi decembrie 2026")
    datetime.date(2026, 12, 1)
    """
    if not isinstance(value, str):
        return None
    text = " ".join(strip_diacritics(value).lower().split())
    match = _TEXT_RE.match(text)
    if match:
        day = 1 if match[1].startswith("int") else int(match[1])
        month, year = _month_number(match[2]), int(match[3])
        if month is None:
            return None
    elif match := _NUM_RE.match(text):
        day, month, year = int(match[1]), int(match[2]), int(match[3])
    elif match := _ISO_RE.match(text):
        year, month, day = int(match[1]), int(match[2]), int(match[3])
    else:
        return None
    try:
        return _dt.date(year, month, day)
    except ValueError:
        return None


def time_to_words(value: _dt.time, words: bool = True) -> str:
    """Say a time of day the way it is announced in Romanian (24-hour clock).

    The hour agrees with the feminine ``ora`` (``ora două``), except ``ora unu`` and
    ``ora douăzeci și unu``;
    a full hour is ``fix``.

    >>> time_to_words(_dt.time(14, 30))
    'ora paisprezece și treizeci de minute'
    >>> time_to_words(_dt.time(1, 0))
    'ora unu fix'
    >>> time_to_words(_dt.time(9, 5), words=False)
    'ora 9 și 5 minute'
    """
    if not isinstance(value, _dt.time):
        raise TypeError("expected a datetime.time")
    # "ora unu", "ora douăzeci și unu" but "ora două", "ora douăzeci și două"
    gender = "m" if value.hour % 10 == 1 else "f"
    hour = number_to_words(value.hour, gender) if words else str(value.hour)
    if value.minute == 0:
        return f"ora {hour} fix"
    return f"ora {hour} și {count_noun(value.minute, 'minut', 'minute', 'n', digits=not words)}"


def format_date_range(start: _dt.date, end: _dt.date, separator: str = "\u2013") -> str:
    """Format a period the short Romanian way, writing shared parts only once.

    The separator is an en dash; it is spaced when the two ends have more than
    one word each.

    >>> import datetime as dt
    >>> format_date_range(dt.date(2026, 12, 1), dt.date(2026, 12, 5))
    '1–5 decembrie 2026'
    >>> format_date_range(dt.date(2026, 11, 28), dt.date(2026, 12, 3))
    '28 noiembrie – 3 decembrie 2026'
    >>> format_date_range(dt.date(2026, 12, 30), dt.date(2027, 1, 2))
    '30 decembrie 2026 – 2 ianuarie 2027'
    """  # noqa: RUF002 -- the en dash is the point
    if end < start:
        raise ValueError("end must not be before start")
    if start == end:
        return format_date(start)
    if (start.year, start.month) == (end.year, end.month):
        return f"{start.day}{separator}{format_date(end)}"
    if start.year == end.year:
        return f"{start.day} {MONTHS[start.month - 1]} {separator} {format_date(end)}"
    return f"{format_date(start)} {separator} {format_date(end)}"
