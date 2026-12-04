"""Roman numerals, as used in Romanian for centuries, monarchs and chapters.

``secolul al XIX-lea``, ``Carol I``, ``capitolul IV``. :func:`century` writes the
century of a year the way it is said and written in Romanian.
"""

import re

from routils.ordinals import ordinal

__all__ = ["century", "from_roman", "to_roman"]

_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]
_ROMAN = re.compile(r"M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})")


def to_roman(n: int) -> str:
    """Write ``n`` (1 to 3999) in Roman numerals.

    >>> to_roman(19), to_roman(2026)
    ('XIX', 'MMXXVI')
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("expected an int")
    if not 1 <= n <= 3999:
        raise ValueError("n must be between 1 and 3999")
    parts = []
    for value, letters in _VALUES:
        count, n = divmod(n, value)
        parts.append(letters * count)
    return "".join(parts)


def from_roman(text: str) -> int | None:
    """Read a Roman numeral (any case); None if it is not a valid, canonical one.

    >>> from_roman("xix"), from_roman("MMXXVI")
    (19, 2026)
    >>> from_roman("IIII") is None
    True
    """
    if not isinstance(text, str):
        return None
    s = text.strip().upper()
    if not s or not _ROMAN.fullmatch(s):
        return None
    total = 0
    for value, letters in _VALUES:
        while s.startswith(letters):
            total += value
            s = s[len(letters):]
    return total


def century(year: int, roman: bool = True) -> str:
    """Return the century of ``year`` as written in Romanian.

    Years 1901-2000 are the twentieth century; ``roman=False`` spells the
    ordinal in words.

    >>> century(1859)
    'secolul al XIX-lea'
    >>> century(2026), century(2000)
    ('secolul al XXI-lea', 'secolul al XX-lea')
    >>> century(101), century(2026, roman=False)
    ('secolul al II-lea', 'secolul al douăzeci și unulea')
    >>> century(50)
    'secolul I'
    """
    if isinstance(year, bool) or not isinstance(year, int):
        raise TypeError("expected an int")
    if year < 1:
        raise ValueError("year must be positive")
    number = (year - 1) // 100 + 1
    if number == 1:
        return "secolul I" if roman else "primul secol"
    return f"secolul al {to_roman(number)}-lea" if roman else f"secolul {ordinal(number)}"
