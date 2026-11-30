"""VAT (TVA) helpers for Romania and Moldova.

Amount helpers work on :class:`~decimal.Decimal` and round to two decimals
half-up, the way invoices are written. Rates change over time, so every
function takes the rate explicitly; :data:`VAT_RATES` lists the rates in force
since 1 August 2025 (Romania) as a convenience.

A Romanian VAT code is the company's CUI prefixed with ``RO`` (``RO14399840``).
"""

from decimal import ROUND_HALF_UP, Decimal

from routils.cui import is_valid_cui, normalize_cui

# (country, kind) -> percent
VAT_RATES: dict[tuple[str, str], Decimal] = {
    ("RO", "standard"): Decimal("21"),
    ("RO", "reduced"): Decimal("11"),
    ("MD", "standard"): Decimal("20"),
    ("MD", "reduced"): Decimal("8"),
}

_CENT = Decimal("0.01")
Number = int | str | Decimal


def _dec(value: Number) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, str, Decimal)):
        raise TypeError("expected an int, str or Decimal")
    return Decimal(value)


def _round(value: Decimal) -> Decimal:
    return value.quantize(_CENT, rounding=ROUND_HALF_UP)


def vat_rate(country: str, kind: str = "standard") -> Decimal:
    """Return the VAT percent for ``country`` (``"RO"``/``"MD"``) and ``kind``.

    >>> vat_rate("RO")
    Decimal('21')
    """
    try:
        return VAT_RATES[(country.upper(), kind)]
    except (KeyError, AttributeError):
        raise ValueError(f"unknown VAT rate: {country!r}, {kind!r}") from None


def vat_amount(net: Number, rate: Number) -> Decimal:
    """Return the VAT due on a net amount.

    >>> vat_amount("100", 21)
    Decimal('21.00')
    """
    return _round(_dec(net) * _dec(rate) / 100)


def add_vat(net: Number, rate: Number) -> Decimal:
    """Return the gross amount (net + VAT).

    >>> add_vat("99.99", 21)
    Decimal('120.99')
    """
    net_d = _dec(net)
    return _round(net_d) + vat_amount(net_d, rate)


def split_gross(gross: Number, rate: Number) -> tuple[Decimal, Decimal]:
    """Split a gross amount into ``(net, vat)``; the two always add up to ``gross``.

    >>> split_gross("121", 21)
    (Decimal('100.00'), Decimal('21.00'))
    """
    gross_d = _round(_dec(gross))
    vat = _round(gross_d * _dec(rate) / (100 + _dec(rate)))
    return gross_d - vat, vat


def format_vat_code(value: str) -> str:
    """Return the Romanian VAT code ``RO<CUI>``; raise ValueError if the CUI is invalid.

    >>> format_vat_code("1439 9840")
    'RO14399840'
    """
    if not is_valid_cui(value):
        raise ValueError(f"invalid CUI: {value!r}")
    return "RO" + normalize_cui(value)
