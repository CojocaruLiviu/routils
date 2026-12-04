"""Dates and times written in Romanian: ``5 martie 2026``, ``joi, 5 martie 2026``, ``ora două fix``.

Parsing accepts full or abbreviated month names (``ian``, ``feb.``, ``mart.``,
``sept``) -- any prefix of at least three letters -- with or without diacritics
and in any letter case, as well as numeric dates in the usual ``DD.MM.YYYY``
form and ISO ``YYYY-MM-DD``.
"""

import calendar
import datetime as _dt
import re

from routils.diacritics import strip_diacritics
from routils.numbers import number_to_words, words_to_number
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


def add_months(value: _dt.date, months: int) -> _dt.date:
    """Move ``months`` calendar months, clamping to the end of a shorter month.

    >>> import datetime
    >>> add_months(datetime.date(2026, 1, 31), 1)
    datetime.date(2026, 2, 28)
    >>> add_months(datetime.date(2026, 12, 4), -12)
    datetime.date(2025, 12, 4)
    """
    if isinstance(months, bool) or not isinstance(months, int):
        raise TypeError("months must be an int")
    index = value.year * 12 + value.month - 1 + months
    year, month = divmod(index, 12)
    day = min(value.day, calendar.monthrange(year, month + 1)[1])
    return value.replace(year=year, month=month + 1, day=day)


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


_RELATIVE_DAYS = {"azi": 0, "astazi": 0, "maine": 1, "poimaine": 2, "ieri": -1, "alaltaieri": -2}
_SPAN_RE = re.compile(r"^(peste|acum|in)\s+(\d+|o|un|una)\s+(zi|zile|saptamana|saptamani|luna|luni)$")
_SPAN_DAYS = {"zi": 1, "zile": 1, "saptamana": 7, "saptamani": 7}
_WEEKDAY_KEYS = [strip_diacritics(day) for day in WEEKDAYS]
_WEEKDAY_ARTICLED = ["lunea", "martea", "miercurea", "joia", "vinerea", "sambata", "duminica"]


def parse_relative_date(value: str, today: _dt.date | None = None) -> _dt.date | None:
    """Parse a date said relative to today, falling back to :func:`parse_date`.

    Understands ``azi``/``astăzi``, ``mâine``, ``poimâine``, ``ieri``,
    ``alaltăieri``, ``peste 3 zile`` / ``în 2 săptămâni`` / ``peste o lună``,
    ``acum 5 zile`` and weekday names (``vineri``, ``vinerea viitoare``: the
    next such day after today). ``today`` defaults to :meth:`datetime.date.today`.

    >>> import datetime as dt
    >>> day = dt.date(2026, 12, 4)   # a Friday
    >>> parse_relative_date("poimâine", day)
    datetime.date(2026, 12, 6)
    >>> parse_relative_date("peste 2 săptămâni", day)
    datetime.date(2026, 12, 18)
    >>> parse_relative_date("luni", day)
    datetime.date(2026, 12, 7)
    >>> parse_relative_date("1 ianuarie 2027", day)
    datetime.date(2027, 1, 1)
    """
    if not isinstance(value, str):
        return None
    base = today or _dt.date.today()
    text = " ".join(strip_diacritics(value).lower().split())
    if text in _RELATIVE_DAYS:
        return base + _dt.timedelta(days=_RELATIVE_DAYS[text])
    if match := _SPAN_RE.match(text):
        direction, count_text, unit = match.groups()
        count = int(count_text) if count_text.isdigit() else 1
        sign = -1 if direction == "acum" else 1
        if unit in _SPAN_DAYS:
            return base + _dt.timedelta(days=sign * count * _SPAN_DAYS[unit])
        return add_months(base, sign * count)
    word = text.removesuffix(" viitoare").removesuffix(" viitor")
    for names in (_WEEKDAY_KEYS, _WEEKDAY_ARTICLED):
        if word in names:
            ahead = (names.index(word) - base.weekday() - 1) % 7 + 1
            return base + _dt.timedelta(days=ahead)
    return parse_date(value)


_CLOCK_RE = re.compile(r"(\d{1,2})(?:[:.h](\d{2}))?")
_SPECIAL_MINUTES = {"jumatate": 30, "un sfert": 15, "sfert": 15}


def _number(text: str) -> int | None:
    text = text.strip().removesuffix(" de minute").removesuffix(" minute").removesuffix(" minut").strip()
    if text in _SPECIAL_MINUTES:
        return _SPECIAL_MINUTES[text]
    if text.isdigit():
        return int(text)
    if text in ("un", "o"):
        return 1
    # only the canonical spelling, so that "douăzeci și unu și un minut" splits one way
    n = words_to_number(text)
    if n is None or text not in {strip_diacritics(number_to_words(n, gender)) for gender in ("m", "f")}:
        return None
    return n


def parse_time(value: str) -> _dt.time | None:
    """Read a time of day: ``14:30``, ``ora 9``, ``nouă și jumătate``, ``zece fără un sfert``.

    Accepts what :func:`time_to_words` writes, digits with ``:`` or ``.``, and
    the spoken forms with ``și`` / ``fără``, ``jumătate`` and ``un sfert``.
    Hours are read as given (24-hour clock); None if the text is not a time.

    >>> parse_time("ora paisprezece și treizeci de minute")
    datetime.time(14, 30)
    >>> parse_time("zece fără un sfert")
    datetime.time(9, 45)
    >>> parse_time("La ora 9.05")
    datetime.time(9, 5)
    """
    if not isinstance(value, str):
        return None
    text = " ".join(strip_diacritics(value).lower().split())
    text = re.sub(r"^(?:la\s+)?(?:ora\s+)?", "", text).removesuffix(" fix").strip()
    if clock := _CLOCK_RE.fullmatch(text):
        hour, minute = int(clock[1]), int(clock[2] or 0)
    else:
        # "douăzeci și unu și un minut": try the whole text, then every și/fără, and keep the
        # first reading that is a valid time
        found = None
        candidates = [(text, "", "")] + [
            (text[: m.start()], m[1], text[m.end() :]) for m in re.finditer(r"\s+(si|fara)\s+", text)
        ]
        for before, sep, after in candidates:
            hour_number, minute_number = _number(before), (_number(after) if sep else 0)
            if hour_number is None or minute_number is None:
                continue
            if sep == "fara":
                hour_number, minute_number = hour_number - 1, 60 - minute_number
            if 0 <= hour_number <= 23 and 0 <= minute_number <= 59:
                found = hour_number, minute_number
                break
        if found is None:
            return None
        hour, minute = found
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        return None
    return _dt.time(hour, minute)


def age(born: _dt.date, on: _dt.date | None = None) -> int:
    """Return the age in full years on ``on`` (default today), e.g. a child's age on the day of departure.

    Someone born on 29 February turns a year older on 1 March in non-leap years.

    >>> import datetime as dt
    >>> age(dt.date(2016, 12, 10), on=dt.date(2026, 12, 4))
    9
    >>> age(dt.date(2016, 12, 4), on=dt.date(2026, 12, 4))
    10
    """
    today = on or _dt.date.today()
    if today < born:
        raise ValueError("on must not be before the birth date")
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))
