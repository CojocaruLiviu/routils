"""Working days in Romania and Moldova: weekdays that are not public holidays.

Saturdays and Sundays are days off; so are the holidays from
:mod:`routils.holidays`. One-off government decisions (bridge days moved to a
Saturday, for example) are not included.
"""

import datetime as _dt

from routils.holidays import is_holiday

_DAY = _dt.timedelta(days=1)


def is_working_day(value: _dt.date, country: str = "RO") -> bool:
    """Return ``True`` when ``value`` is a working day in ``country``.

    >>> import datetime
    >>> is_working_day(datetime.date(2026, 12, 1))   # Ziua Națională
    False
    >>> is_working_day(datetime.date(2026, 12, 1), "MD")
    True
    """
    return value.weekday() < 5 and not is_holiday(value, country)


def next_working_day(value: _dt.date, country: str = "RO") -> _dt.date:
    """Return the first working day strictly after ``value``.

    >>> import datetime
    >>> next_working_day(datetime.date(2026, 12, 24))
    datetime.date(2026, 12, 28)
    """
    return add_working_days(value, 1, country)


def add_working_days(value: _dt.date, days: int, country: str = "RO") -> _dt.date:
    """Move ``days`` working days forward (or backward when negative) from ``value``.

    ``value`` itself is never counted, so ``days=0`` returns it unchanged.

    >>> import datetime
    >>> add_working_days(datetime.date(2026, 4, 9), 1)   # Thursday before Easter
    datetime.date(2026, 4, 14)
    >>> add_working_days(datetime.date(2026, 4, 14), -1)
    datetime.date(2026, 4, 9)
    """
    if isinstance(days, bool) or not isinstance(days, int):
        raise TypeError("days must be an int")
    step = _DAY if days > 0 else -_DAY
    current = value
    for _ in range(abs(days)):
        current += step
        while not is_working_day(current, country):
            current += step
    return current


def working_days_between(start: _dt.date, end: _dt.date, country: str = "RO") -> int:
    """Count the working days from ``start`` to ``end``, both included.

    >>> import datetime
    >>> working_days_between(datetime.date(2026, 12, 1), datetime.date(2026, 12, 31))
    21
    >>> working_days_between(datetime.date(2026, 12, 1), datetime.date(2026, 12, 31), "MD")
    22
    """
    if end < start:
        raise ValueError("end must not be before start")
    count = 0
    current = start
    while current <= end:
        count += is_working_day(current, country)
        current += _DAY
    return count


def working_days_in_month(year: int, month: int, country: str = "RO") -> int:
    """Count the working days of a month, as used for payroll and timesheets.

    >>> working_days_in_month(2026, 12)   # 1 and 25 December are off
    21
    >>> working_days_in_month(2026, 12, "MD")
    22
    """
    if not 1 <= month <= 12:
        raise ValueError("month must be between 1 and 12")
    first = _dt.date(year, month, 1)
    last = _dt.date(year + month // 12, month % 12 + 1, 1) - _DAY
    return working_days_between(first, last, country)
