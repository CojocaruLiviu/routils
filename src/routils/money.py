"""Amounts of money in Romanian words (``o sută douăzeci de lei și cincizeci de bani``).

Supported currencies: ``RON`` and ``MDL`` (lei / bani), ``EUR`` (euro / eurocenți),
``USD`` (dolari / cenți), ``UAH`` (grivne / copeici), ``GBP`` (lire sterline /
pence) and ``CHF`` (franci elvețieni / centimi).
"""

import re
from decimal import ROUND_HALF_UP, Decimal

from routils.plural import count_noun

__all__ = [
    "CURRENCIES", "amount_in_full", "amount_to_words", "count_noun", "format_amount", "parse_amount", "split_amount",
]

# currency -> ((singular, plural, gender) for units, (singular, plural, gender) for cents)
CURRENCIES = {
    "RON": (("leu", "lei", "m"), ("ban", "bani", "m")),
    "MDL": (("leu", "lei", "m"), ("ban", "bani", "m")),
    "EUR": (("euro", "euro", "m"), ("eurocent", "eurocenți", "m")),
    "USD": (("dolar", "dolari", "m"), ("cent", "cenți", "m")),
    "UAH": (("grivnă", "grivne", "f"), ("copeică", "copeici", "f")),
    "GBP": (("liră sterlină", "lire sterline", "f"), ("penny", "pence", "m")),
    "CHF": (("franc elvețian", "franci elvețieni", "m"), ("centim", "centimi", "m")),
}


def amount_to_words(amount: int | float | str | Decimal, currency: str = "RON", show_zero_cents: bool = False) -> str:
    """Spell a money amount in Romanian.

    ``amount`` may be an int, a :class:`~decimal.Decimal` or a numeric string;
    it is rounded to two decimals. Floats are accepted but converted through
    ``str`` to avoid binary rounding surprises.

    >>> amount_to_words("123.50")
    'o sută douăzeci și trei de lei și cincizeci de bani'
    >>> amount_to_words(1, "EUR")
    'un euro'
    """
    try:
        units_noun, cents_noun = CURRENCIES[currency.upper()]
    except (KeyError, AttributeError):
        raise ValueError(f"unsupported currency: {currency!r}") from None
    if isinstance(amount, bool):
        raise TypeError("expected a number")
    value = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if value < 0:
        return "minus " + amount_to_words(-value, currency, show_zero_cents)
    units = int(value)
    cents = int((value - units) * 100)
    text = count_noun(units, *units_noun) if units or not cents else ""
    if cents or show_zero_cents:
        cents_text = count_noun(cents, *cents_noun)
        text = f"{text} și {cents_text}" if text else cents_text
    return text


def format_amount(amount: int | str | Decimal, currency: str | None = None, decimals: int = 2) -> str:
    """Format an amount the Romanian way: ``.`` between thousands, ``,`` before decimals.

    >>> format_amount("1234567.5")
    '1.234.567,50'
    >>> format_amount(-1500, "MDL", decimals=0)
    '-1.500 MDL'
    """
    if isinstance(amount, bool) or not isinstance(amount, (int, str, Decimal)):
        raise TypeError("expected an int, str or Decimal")
    if decimals < 0:
        raise ValueError("decimals must not be negative")
    value = Decimal(amount).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    text = f"{value:,.{decimals}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    return f"{text} {currency.upper()}" if currency else text


def _grouped(whole: str, sep: str) -> bool:
    return re.fullmatch(r"-?\d{1,3}(?:" + re.escape(sep) + r"\d{3})*", whole) is not None


def parse_amount(text: str) -> Decimal | None:
    """Parse ``1.234,56``, ``1 234,56 lei`` or ``1234.56`` into a Decimal; None if not a number.

    A single ``.`` or ``,`` followed by exactly three digits is read as a
    thousands separator (``1.500`` is one thousand five hundred).

    >>> parse_amount("1.234,56 lei")
    Decimal('1234.56')
    """
    if not isinstance(text, str):
        return None
    s = text.strip()
    for suffix in ("lei", "ron", "mdl", "eur", "€", "usd", "$", "uah", "₴", "gbp", "£", "chf"):
        if s.lower().endswith(suffix):
            s = s[: -len(suffix)].strip()
            break
    s = s.replace(" ", "").replace("\u00a0", "")
    if not re.fullmatch(r"-?\d[\d.,]*", s):
        return None
    if "," in s and "." in s:
        thousands, dec = (".", ",") if s.rfind(",") > s.rfind(".") else (",", ".")
        whole, _, frac = s.partition(dec)
        if not _grouped(whole, thousands) or not frac.isdigit():
            return None
        s = whole.replace(thousands, "") + "." + frac
    elif s.count(",") + s.count(".") > 1 or re.fullmatch(r"-?\d{1,3}[.,]\d{3}", s):
        sep = "," if "," in s else "."
        if not _grouped(s, sep):
            return None
        s = s.replace(sep, "")
    else:
        s = s.replace(",", ".")
    if not re.fullmatch(r"-?\d+(\.\d+)?", s):
        return None
    return Decimal(s)


def amount_in_full(amount: int | str | Decimal, currency: str = "RON", capitalize: bool = False) -> str:
    """Write an amount in figures followed by words, as required in contracts and receipts.

    With ``capitalize=True`` the words start with a capital letter, the usual
    style on invoices (``Suma: O mie de lei``).

    >>> amount_in_full("1234.5", "MDL")
    '1.234,50 MDL (o mie două sute treizeci și patru de lei și cincizeci de bani)'
    >>> amount_in_full(100, capitalize=True)
    '100,00 RON (O sută de lei)'
    """
    words = amount_to_words(amount, currency)
    if capitalize:
        words = words[0].upper() + words[1:]
    return f"{format_amount(amount, currency)} ({words})"


def split_amount(total: int | str | Decimal, parts: int, last_takes_rest: bool = False) -> list[Decimal]:
    """Split ``total`` into ``parts`` payments that differ by at most one ban and add up exactly.

    Useful for installments (rate) and for sharing a bill. The extra bani go
    to the first payments, or all to the last one with ``last_takes_rest=True``.

    >>> split_amount("100", 3)
    [Decimal('33.34'), Decimal('33.33'), Decimal('33.33')]
    >>> split_amount("100", 3, last_takes_rest=True)
    [Decimal('33.33'), Decimal('33.33'), Decimal('33.34')]
    """
    if isinstance(parts, bool) or not isinstance(parts, int):
        raise TypeError("parts must be an int")
    if parts < 1:
        raise ValueError("parts must be at least 1")
    if isinstance(total, bool) or not isinstance(total, (int, str, Decimal)):
        raise TypeError("expected an int, str or Decimal")
    cents = int(Decimal(total).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) * 100)
    sign = -1 if cents < 0 else 1
    share, extra = divmod(abs(cents), parts)
    if last_takes_rest:
        amounts = [share] * (parts - 1) + [share + extra]
    else:
        amounts = [share + 1] * extra + [share] * (parts - extra)
    return [Decimal(sign * amount).scaleb(-2) for amount in amounts]
