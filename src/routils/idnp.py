"""Validation of the Moldovan personal identification number (IDNP).

An IDNP has 13 digits. The last digit is a check digit: the first 12 digits
are multiplied by the repeating weights 7, 3, 1, summed, and the check digit
is that sum modulo 10.
"""

_WEIGHTS = (7, 3, 1)


def idnp_check_digit(first12: str) -> int:
    """Return the check digit for the first 12 digits of an IDNP."""
    if len(first12) != 12 or not first12.isdigit():
        raise ValueError("expected exactly 12 digits")
    return sum(int(d) * _WEIGHTS[i % 3] for i, d in enumerate(first12)) % 10


def is_valid_idnp(value: str) -> bool:
    """Return True if ``value`` is a well-formed IDNP with a correct check digit.

    Spaces are ignored, so ``"2002 0000 0000 9"`` is accepted.
    """
    if not isinstance(value, str):
        return False
    digits = value.replace(" ", "")
    if len(digits) != 13 or not digits.isdigit():
        return False
    return idnp_check_digit(digits[:12]) == int(digits[12])


def make_md_code(kind: str, year: int, office: int, serial: int) -> str:
    """Build a 13-digit Moldovan code: ``kind`` digit, year, office, serial, check digit.

    ``kind`` is ``"2"`` for an IDNP and ``"1"`` for an IDNO; see :func:`make_idnp`.
    """
    if kind not in ("1", "2"):
        raise ValueError('kind must be "1" (IDNO) or "2" (IDNP)')
    if not 1990 <= year <= 2999:
        raise ValueError("year must be between 1990 and 2999")
    if not 0 <= office <= 999:
        raise ValueError("office must be between 0 and 999")
    if not 0 <= serial <= 99999:
        raise ValueError("serial must be between 0 and 99999")
    first12 = f"{kind}{year % 1000:03d}{office:03d}{serial:05d}"
    return first12 + str(idnp_check_digit(first12))


def make_idnp(year: int = 2002, office: int = 0, serial: int = 1) -> str:
    """Build a valid IDNP, for test fixtures and sample data.

    The layout follows real numbers: ``2``, the last three digits of the year
    the number was assigned, a three-digit office code, a five-digit serial
    and the check digit.

    >>> make_idnp(2002, 0, 9)
    '2002000000097'
    """
    return make_md_code("2", year, office, serial)
