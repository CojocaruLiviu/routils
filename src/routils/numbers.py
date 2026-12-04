"""Romanian numbers in words, as written on invoices, contracts and cheques.

Romanian number words agree in gender with the noun they count:

* masculine: ``doi lei``, ``douăzeci și unu de lei``
* feminine: ``două mii``, ``douăzeci și una de mii``
* neuter: ``două milioane``, ``douăzeci și unu de milioane``

Counts whose last two digits are 00 or 20..99 take the preposition ``de``
before the noun (``douăzeci de lei``, ``o sută de lei``); 1..19 do not
(``nouăsprezece lei``, ``o sută cinci lei``). :func:`needs_de` exposes that rule.
"""

import re
from decimal import Decimal

from routils.diacritics import strip_diacritics

_UNITS = ["zero", "unu", "doi", "trei", "patru", "cinci", "șase", "șapte", "opt", "nouă"]
_TEENS = ["zece", "unsprezece", "doisprezece", "treisprezece", "paisprezece", "cincisprezece",
          "șaisprezece", "șaptesprezece", "optsprezece", "nouăsprezece"]
_TENS = ["", "", "douăzeci", "treizeci", "patruzeci", "cincizeci", "șaizeci", "șaptezeci", "optzeci", "nouăzeci"]

# (value, singular, plural, gender of the noun)
_SCALES = [
    (10**9, "un miliard", "miliarde", "n"),
    (10**6, "un milion", "milioane", "n"),
    (10**3, "o mie", "mii", "f"),
]

GENDERS = ("m", "f", "n")


def needs_de(n: int) -> bool:
    """Return True if a count of ``n`` takes ``de`` before the noun (``20 de lei``)."""
    r = abs(n) % 100
    return n != 0 and (r == 0 or r >= 20)


def _unit(d: int, gender: str) -> str:
    if d == 1:
        return "una" if gender == "f" else "unu"
    if d == 2:
        return "doi" if gender == "m" else "două"
    return _UNITS[d]


def _below_100(n: int, gender: str) -> str:
    if n < 10:
        return _unit(n, gender)
    if n < 20:
        if n == 12 and gender != "m":
            return "douăsprezece"
        return _TEENS[n - 10]
    tens, unit = divmod(n, 10)
    if unit == 0:
        return _TENS[tens]
    return f"{_TENS[tens]} și {_unit(unit, gender)}"


def _below_1000(n: int, gender: str) -> str:
    hundreds, rest = divmod(n, 100)
    parts = []
    if hundreds == 1:
        parts.append("o sută")
    elif hundreds > 1:
        parts.append(f"{_unit(hundreds, 'f')} sute")
    if rest:
        parts.append(_below_100(rest, gender))
    return " ".join(parts)


def _scaled(count: int, singular: str, plural: str, gender: str) -> str:
    if count == 1:
        return singular
    words = _below_1000(count, gender)
    return f"{words} de {plural}" if needs_de(count) else f"{words} {plural}"


def number_to_words(n: int, gender: str = "m") -> str:
    """Spell the integer ``n`` in Romanian.

    ``gender`` is the gender of the counted noun: ``"m"`` (default), ``"f"`` or ``"n"``.

    >>> number_to_words(1234)
    'o mie două sute treizeci și patru'
    >>> number_to_words(22, gender="f")
    'douăzeci și două'
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("expected an int")
    if gender not in GENDERS:
        raise ValueError(f"gender must be one of {GENDERS}")
    if n < 0:
        return "minus " + number_to_words(-n, gender)
    if n >= 10**12:
        raise ValueError("numbers of 10^12 or more are not supported")
    if n == 0:
        return "zero"
    parts = []
    for value, singular, plural, noun_gender in _SCALES:
        count, n = divmod(n, value)
        if count:
            parts.append(_scaled(count, singular, plural, noun_gender))
    if n:
        parts.append(_below_1000(n, gender))
    return " ".join(parts)


def _parse_decimal(text: str) -> Decimal | None:
    s = text.strip().replace(" ", "").replace("\u00a0", "")
    if "," in s and "." in s:
        thousands = "." if s.rfind(",") > s.rfind(".") else ","
        s = s.replace(thousands, "")
    s = s.replace(",", ".")
    return Decimal(s) if re.fullmatch(r"-?\d+(?:\.\d+)?", s) else None


def decimal_to_words(value: int | str | Decimal, gender: str = "m") -> str:
    """Spell a decimal number the way it is read aloud: ``trei virgulă paisprezece``.

    The digits after the comma are read as one number, with each leading zero
    said as ``zero`` (``0,05`` is ``zero virgulă zero cinci``); trailing zeros
    are kept as written. In strings a lone ``,`` or ``.`` is the decimal mark
    (``3,141`` and ``3.141`` are both pi-ish); with both present the last one is
    (``1.234,5``).

    >>> decimal_to_words("3,14")
    'trei virgulă paisprezece'
    >>> decimal_to_words("0.05")
    'zero virgulă zero cinci'
    >>> decimal_to_words("2,5", gender="f")
    'două virgulă cinci'
    """
    if isinstance(value, bool) or not isinstance(value, (int, str, Decimal)):
        raise TypeError("expected an int, str or Decimal")
    number = _parse_decimal(value) if isinstance(value, str) else Decimal(value)
    if number is None or not number.is_finite():
        raise ValueError(f"not a number: {value!r}")
    sign, text = ("minus ", f"{-number:f}") if number < 0 else ("", f"{number:f}")
    whole, _, fraction = text.partition(".")
    words = number_to_words(int(whole), gender)
    if fraction:
        digits = fraction.lstrip("0")
        zeros = ["zero"] * (len(fraction) - len(digits))
        rest = [number_to_words(int(digits))] if digits else []
        words += " virgulă " + " ".join(zeros + rest)
    return sign + words


def percent_to_words(value: int | str | Decimal) -> str:
    """Spell a percentage: ``douăzeci la sută``, ``doi virgulă cinci la sută``.

    A trailing ``%`` in a string is ignored.

    >>> percent_to_words("19%")
    'nouăsprezece la sută'
    >>> percent_to_words("2,5")
    'doi virgulă cinci la sută'
    """
    if isinstance(value, str):
        value = value.strip().removesuffix("%").strip()
    return decimal_to_words(value) + " la sută"


def _word_values() -> dict[str, int]:
    values = {"un": 1, "una": 1, "o": 1, "doua": 2}
    for i, word in enumerate(_UNITS):
        values[strip_diacritics(word)] = i
    for i, word in enumerate(_TEENS):
        values[strip_diacritics(word)] = 10 + i
    values["douasprezece"] = 12
    for i, word in enumerate(_TENS[2:], 2):
        values[strip_diacritics(word)] = 10 * i
    return values


_WORD_VALUES = _word_values()
_SCALE_WORDS = {"mie": 10**3, "mii": 10**3, "milion": 10**6, "milioane": 10**6, "miliard": 10**9, "miliarde": 10**9}


def words_to_number(text: str) -> int | None:
    """Read a number written in Romanian words; None if the text is not one.

    The inverse of :func:`number_to_words`, forgiving about diacritics, letter
    case and the feminine forms (``douăzeci și două de mii``).

    >>> words_to_number("o mie două sute treizeci și patru")
    1234
    >>> words_to_number("Doua sute de mii")
    200000
    >>> words_to_number("minus cinci")
    -5
    """
    if not isinstance(text, str):
        return None
    words = strip_diacritics(text).lower().replace("-", " ").split()
    sign = 1
    if words[:1] == ["minus"]:
        sign, words = -1, words[1:]
    words = [w for w in words if w not in ("si", "de")]
    if not words:
        return None
    total, current, last_scale = 0, 0, 10**12
    for word in words:
        if word in _WORD_VALUES:
            current += _WORD_VALUES[word]
        elif word in ("suta", "sute"):
            current = (current or 1) * 100
        elif word in _SCALE_WORDS and _SCALE_WORDS[word] < last_scale:
            last_scale = _SCALE_WORDS[word]
            total += (current or 1) * last_scale
            current = 0
        else:
            return None
    return sign * (total + current)
