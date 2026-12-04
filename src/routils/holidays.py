"""Public holidays in Romania and Moldova, including Orthodox Easter.

Romania: Codul muncii, art. 139, with the days added since 2017 (24 ianuarie
and 1 iunie from 2017, Vinerea Mare from 2018, 6 and 7 ianuarie from 2024).
Moldova: Codul muncii, art. 111.

Both countries follow the Orthodox (Julian) Easter. Holidays that fall on a
weekend are not moved. Years before 2017 are not supported, because the lists
changed several times before then.
"""

import datetime as _dt

COUNTRIES = ("RO", "MD")
FIRST_YEAR = 2017


def orthodox_easter(year: int) -> _dt.date:
    """Return the date of Orthodox Easter in ``year`` (Gregorian calendar).

    Meeus' Julian algorithm, shifted by the Julian--Gregorian difference.

    >>> orthodox_easter(2026)
    datetime.date(2026, 4, 12)
    >>> orthodox_easter(2027)
    datetime.date(2027, 5, 2)
    """
    if isinstance(year, bool) or not isinstance(year, int):
        raise TypeError("expected an int year")
    if not 1583 <= year <= 9999:
        raise ValueError("year must be between 1583 and 9999")
    a, b, c = year % 4, year % 7, year % 19
    d = (19 * c + 15) % 30
    e = (2 * a + 4 * b - d + 34) % 7
    month, day = divmod(d + e + 114, 31)
    julian_to_gregorian = year // 100 - year // 400 - 2
    return _dt.date(year, month, day + 1) + _dt.timedelta(days=julian_to_gregorian)


def _check(year: int, country: str) -> str:
    country = country.upper()
    if country not in COUNTRIES:
        raise ValueError(f"country must be one of {COUNTRIES}")
    if isinstance(year, bool) or not isinstance(year, int):
        raise TypeError("expected an int year")
    if year < FIRST_YEAR:
        raise ValueError(f"years before {FIRST_YEAR} are not supported")
    return country


def _romania(year: int, easter: _dt.date) -> list[tuple[_dt.date, str]]:
    day = _dt.timedelta(days=1)
    days = [
        (_dt.date(year, 1, 1), "Anul Nou"),
        (_dt.date(year, 1, 2), "Anul Nou"),
        (_dt.date(year, 1, 24), "Ziua Unirii Principatelor Române"),
        (easter, "Paștele"),
        (easter + day, "Paștele"),
        (_dt.date(year, 5, 1), "Ziua Muncii"),
        (_dt.date(year, 6, 1), "Ziua Copilului"),
        (easter + 49 * day, "Rusaliile"),
        (easter + 50 * day, "Rusaliile"),
        (_dt.date(year, 8, 15), "Adormirea Maicii Domnului"),
        (_dt.date(year, 11, 30), "Sfântul Andrei"),
        (_dt.date(year, 12, 1), "Ziua Națională a României"),
        (_dt.date(year, 12, 25), "Crăciunul"),
        (_dt.date(year, 12, 26), "Crăciunul"),
    ]
    if year >= 2018:
        days.append((easter - 2 * day, "Vinerea Mare"))
    if year >= 2024:
        days += [(_dt.date(year, 1, 6), "Boboteaza"), (_dt.date(year, 1, 7), "Sfântul Ioan Botezătorul")]
    return days


def _moldova(year: int, easter: _dt.date) -> list[tuple[_dt.date, str]]:
    day = _dt.timedelta(days=1)
    return [
        (_dt.date(year, 1, 1), "Anul Nou"),
        (_dt.date(year, 1, 7), "Nașterea lui Isus Hristos (Crăciunul pe stil vechi)"),
        (_dt.date(year, 1, 8), "Nașterea lui Isus Hristos (Crăciunul pe stil vechi)"),
        (_dt.date(year, 3, 8), "Ziua internațională a femeii"),
        (easter, "Paștele"),
        (easter + day, "Paștele"),
        (easter + 8 * day, "Paștele Blajinilor"),
        (_dt.date(year, 5, 1), "Ziua internațională a solidarității oamenilor muncii"),
        (_dt.date(year, 5, 9), "Ziua Victoriei și Ziua Europei"),
        (_dt.date(year, 6, 1), "Ziua Ocrotirii Copilului"),
        (_dt.date(year, 8, 27), "Ziua Independenței"),
        (_dt.date(year, 8, 31), "Limba noastră"),
        (_dt.date(year, 12, 25), "Nașterea lui Isus Hristos (Crăciunul pe stil nou)"),
    ]


def holidays(year: int, country: str = "RO") -> list[tuple[_dt.date, str]]:
    """Return the public holidays of ``year`` as sorted ``(date, name)`` pairs.

    >>> [d.isoformat() for d, _ in holidays(2026, "MD")][:4]
    ['2026-01-01', '2026-01-07', '2026-01-08', '2026-03-08']
    >>> len(holidays(2026, "RO"))
    17
    """
    country = _check(year, country)
    easter = orthodox_easter(year)
    days = _romania(year, easter) if country == "RO" else _moldova(year, easter)
    return sorted(days)


def holiday_name(value: _dt.date, country: str = "RO") -> str | None:
    """Return the name of the holiday on ``value``, or ``None`` on an ordinary day.

    >>> import datetime
    >>> holiday_name(datetime.date(2026, 12, 1))
    'Ziua Națională a României'
    >>> holiday_name(datetime.date(2026, 8, 31), "MD")
    'Limba noastră'
    """
    for day, name in holidays(value.year, country):
        if day == value:
            return name
    return None


def is_holiday(value: _dt.date, country: str = "RO") -> bool:
    """Return ``True`` when ``value`` is a public holiday in ``country``.

    >>> import datetime
    >>> is_holiday(datetime.date(2026, 4, 10))  # Vinerea Mare
    True
    >>> is_holiday(datetime.date(2026, 4, 10), "MD")
    False
    """
    return holiday_name(value, country) is not None


def holidays_between(start: _dt.date, end: _dt.date, country: str = "RO") -> list[tuple[_dt.date, str]]:
    """Return the holidays from ``start`` to ``end``, both included, in date order.

    Handy for showing which days off fall inside a trip or a leave request.

    >>> import datetime as dt
    >>> holidays_between(dt.date(2026, 12, 20), dt.date(2027, 1, 3))  # doctest: +NORMALIZE_WHITESPACE
    [(datetime.date(2026, 12, 25), 'Crăciunul'), (datetime.date(2026, 12, 26), 'Crăciunul'),
     (datetime.date(2027, 1, 1), 'Anul Nou'), (datetime.date(2027, 1, 2), 'Anul Nou')]
    """
    if end < start:
        raise ValueError("end must not be before start")
    found = []
    for year in range(start.year, end.year + 1):
        found += [(day, name) for day, name in holidays(year, country) if start <= day <= end]
    return found


def next_holiday(after: _dt.date, country: str = "RO") -> tuple[_dt.date, str]:
    """Return the first holiday strictly after ``after``.

    >>> import datetime as dt
    >>> next_holiday(dt.date(2026, 12, 4))
    (datetime.date(2026, 12, 25), 'Crăciunul')
    >>> next_holiday(dt.date(2026, 12, 4), "MD")
    (datetime.date(2026, 12, 25), 'Nașterea lui Isus Hristos (Crăciunul pe stil nou)')
    """
    for year in (after.year, after.year + 1):
        for day, name in holidays(year, country):
            if day > after:
                return day, name
    raise AssertionError("unreachable: every year has holidays")  # pragma: no cover
