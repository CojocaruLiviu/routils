"""Dates written in Romanian: ``5 martie 2026``, ``joi, 5 martie 2026``.

Parsing accepts full or abbreviated month names (``ian``, ``feb.``, ``sept``),
with or without diacritics and in any letter case, as well as numeric dates in
the usual ``DD.MM.YYYY`` form.
"""

import datetime as _dt
import re

from routils.diacritics import strip_diacritics

MONTHS = [
    "ianuarie", "februarie", "martie", "aprilie", "mai", "iunie",
    "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie",
]
WEEKDAYS = ["luni", "marți", "miercuri", "joi", "vineri", "sâmbătă", "duminică"]

_ABBREV = {"ian": 1, "feb": 2, "mar": 3, "apr": 4, "mai": 5, "iun": 6, "iul": 7,
           "aug": 8, "sep": 9, "sept": 9, "oct": 10, "noi": 11, "nov": 11, "dec": 12}
_TEXT_RE = re.compile(r"^(?:[a-z]+,?\s+)?(\d{1,2})\s+([a-z]+)\.?\s+(\d{4})$")
_NUM_RE = re.compile(r"^(\d{1,2})[./-](\d{1,2})[./-](\d{4})$")


def month_name(month: int) -> str:
    """Return the Romanian name of ``month`` (1-12), lowercase."""
    if not 1 <= month <= 12:
        raise ValueError("month must be between 1 and 12")
    return MONTHS[month - 1]


def format_date(value: _dt.date, weekday: bool = False) -> str:
    """Format a date as ``5 martie 2026`` (``joi, 5 martie 2026`` with ``weekday=True``)."""
    text = f"{value.day} {MONTHS[value.month - 1]} {value.year}"
    if weekday:
        text = f"{WEEKDAYS[value.weekday()]}, {text}"
    return text


def _month_number(word: str) -> int | None:
    for i, name in enumerate(MONTHS, 1):
        if word == name:
            return i
    return _ABBREV.get(word)


def parse_date(value: str) -> _dt.date | None:
    """Parse a Romanian date such as ``5 martie 2026`` or ``05.03.2026``; return None if invalid."""
    if not isinstance(value, str):
        return None
    text = " ".join(strip_diacritics(value).lower().split())
    match = _TEXT_RE.match(text)
    if match:
        day, month, year = int(match[1]), _month_number(match[2]), int(match[3])
        if month is None:
            return None
    else:
        match = _NUM_RE.match(text)
        if not match:
            return None
        day, month, year = int(match[1]), int(match[2]), int(match[3])
    try:
        return _dt.date(year, month, day)
    except ValueError:
        return None
