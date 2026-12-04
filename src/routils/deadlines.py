"""Legal deadlines (``termene``) counted the way Romanian and Moldovan law counts them.

* A term in days does not count the day it starts from; it ends on the last day
  (Codul civil RO art. 2553; the Moldovan Civil Code counts the same way).
* Romanian civil procedure counts *free days* (``zile libere``, Codul de
  procedură civilă art. 181): neither the first nor the last day is counted,
  so the act can be done on the day after. Use ``procedural=True``.
* A term in months ends on the same day of the last month, or on the last day
  of that month when it has no such day (31 January + 1 month = 28 February).
* When the last day is not a working day, the term moves to the next working
  day (see :mod:`routils.workdays`).
"""

import calendar
import datetime as _dt

from routils.workdays import is_working_day, next_working_day

__all__ = ["add_months", "legal_deadline"]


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


def legal_deadline(
    start: _dt.date,
    *,
    days: int = 0,
    months: int = 0,
    procedural: bool = False,
    country: str = "RO",
) -> _dt.date:
    """Return the last day on which an act can still be done.

    ``start`` is the day the term starts to run (communication, signature...).
    Give ``days`` or ``months`` (or both: months are added first).

    >>> import datetime
    >>> legal_deadline(datetime.date(2026, 12, 4), days=15)   # ends on Saturday
    datetime.date(2026, 12, 21)
    >>> legal_deadline(datetime.date(2026, 12, 4), days=10, procedural=True)
    datetime.date(2026, 12, 15)
    >>> legal_deadline(datetime.date(2026, 10, 30), months=1)  # 30 Nov is Sf. Andrei
    datetime.date(2026, 12, 2)
    """
    for name, number in (("days", days), ("months", months)):
        if isinstance(number, bool) or not isinstance(number, int):
            raise TypeError(f"{name} must be an int")
        if number < 0:
            raise ValueError(f"{name} must not be negative")
    if not days and not months:
        raise ValueError("give days or months")
    end = add_months(start, months) + _dt.timedelta(days=days + (1 if procedural else 0))
    return end if is_working_day(end, country) else next_working_day(end, country)
