"""Validation of the Romanian personal numeric code (CNP).

Layout: S YY MM DD JJ NNN C
  S   sex and century (1/2: 1900s, 3/4: 1800s, 5/6: 2000s, 7/8: residents, 9: foreigners)
  YYMMDD  date of birth
  JJ  county code (01-52, or 70 for registrations without a county)
  NNN serial number
  C   check digit: sum of the first 12 digits times 279146358279, modulo 11 (10 becomes 1)
"""

import datetime as _dt

from routils.counties import county_by_cnp_code

_WEIGHTS = "279146358279"
_CENTURY = {"1": 1900, "2": 1900, "3": 1800, "4": 1800, "5": 2000, "6": 2000}


def cnp_check_digit(first12: str) -> int:
    """Return the check digit for the first 12 digits of a CNP."""
    if len(first12) != 12 or not first12.isdigit():
        raise ValueError("expected exactly 12 digits")
    rest = sum(int(d) * int(w) for d, w in zip(first12, _WEIGHTS, strict=True)) % 11
    return 1 if rest == 10 else rest


def cnp_birth_date(value: str) -> _dt.date | None:
    """Return the date of birth encoded in a CNP, or None if it cannot be determined.

    For residents and foreigners (S = 7, 8, 9) the century is not encoded, so None is returned.
    """
    century = _CENTURY.get(value[:1])
    if century is None:
        return None
    try:
        return _dt.date(century + int(value[1:3]), int(value[3:5]), int(value[5:7]))
    except ValueError:
        return None


def is_valid_cnp(value: str) -> bool:
    """Return True if ``value`` is a well-formed CNP with a plausible date, county and check digit."""
    if not isinstance(value, str):
        return False
    cnp = value.replace(" ", "")
    if len(cnp) != 13 or not cnp.isdigit() or cnp[0] == "0":
        return False
    if cnp[0] in _CENTURY:
        if cnp_birth_date(cnp) is None:
            return False
    else:
        # century unknown: check month/day against a leap year
        try:
            _dt.date(2000, int(cnp[3:5]), int(cnp[5:7]))
        except ValueError:
            return False
    county = int(cnp[7:9])
    if not (1 <= county <= 52 or county == 70):
        return False
    return cnp_check_digit(cnp[:12]) == int(cnp[12])


def cnp_county(value: str) -> str | None:
    """Return the county name encoded in a valid CNP.

    Returns ``"fără județ"`` for code 70 and None for an invalid CNP.
    """
    if not is_valid_cnp(value):
        return None
    code = int(value.replace(" ", "")[7:9])
    if code == 70:
        return "fără județ"
    return county_by_cnp_code(code)


def cnp_sex(value: str) -> str | None:
    """Return ``"M"`` or ``"F"`` for a valid CNP (odd first digit is male), None otherwise.

    Foreigners (first digit 9) have no sex encoded, so None is returned.

    >>> cnp_sex("1800101221144"), cnp_sex("2960229460013")
    ('M', 'F')
    """
    if not is_valid_cnp(value):
        return None
    first = value.replace(" ", "")[0]
    if first == "9":
        return None
    return "M" if int(first) % 2 else "F"


def cnp_age(value: str, on: _dt.date | None = None) -> int | None:
    """Return the age in full years of the CNP holder on ``on`` (default today).

    None for an invalid CNP or one whose century is not encoded. Someone born
    on 29 February turns a year older on 1 March in non-leap years.

    >>> import datetime
    >>> cnp_age("1800101221144", on=datetime.date(2026, 12, 4))
    46
    """
    if not is_valid_cnp(value):
        return None
    born = cnp_birth_date(value.replace(" ", ""))
    if born is None:
        return None
    today = on or _dt.date.today()
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


def make_cnp(born: _dt.date, sex: str, county: int = 40, serial: int = 1) -> str:
    """Build a valid CNP, for test fixtures and sample data.

    ``sex`` is ``"M"`` or ``"F"``; the first digit follows from it and the
    century of ``born`` (1800-2099). ``county`` is a CNP county code (1-52 or 70).

    >>> import datetime
    >>> make_cnp(datetime.date(1980, 1, 1), "M", county=22, serial=114)
    '1800101221144'
    """
    if sex not in ("M", "F"):
        raise ValueError('sex must be "M" or "F"')
    centuries = {1800: 3, 1900: 1, 2000: 5}
    base = born.year // 100 * 100
    if base not in centuries:
        raise ValueError("year must be between 1800 and 2099")
    if not (1 <= county <= 52 or county == 70):
        raise ValueError("county must be 1-52 or 70")
    if not 1 <= serial <= 999:
        raise ValueError("serial must be between 1 and 999")
    first = centuries[base] + (sex == "F")
    first12 = f"{first}{born.year % 100:02d}{born.month:02d}{born.day:02d}{county:02d}{serial:03d}"
    return first12 + str(cnp_check_digit(first12))
