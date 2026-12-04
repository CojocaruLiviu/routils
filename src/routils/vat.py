"""VAT (TVA) helpers for Romania and Moldova.

Amount helpers work on :class:`~decimal.Decimal` and round to two decimals
half-up, the way invoices are written. Rates change over time, so every
function takes the rate explicitly; :data:`VAT_RATES` lists the rates in force
since 1 August 2025 (Romania) as a convenience.

A Romanian VAT code is the company's CUI prefixed with ``RO`` (``RO14399840``).
"""

from collections.abc import Iterable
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


def vat_breakdown(
    lines: Iterable[tuple[Number, Number]], per_line: bool = False
) -> list[tuple[Decimal, Decimal, Decimal]]:
    """Group invoice lines ``(net, rate)`` by rate into ``(rate, net, vat)`` rows, highest rate first.

    By default the VAT of each rate is computed once on the summed net amount;
    with ``per_line=True`` it is computed on every line and then added, which is
    what some invoicing programs do (the totals can differ by a ban or two).

    >>> vat_breakdown([("10.01", 21), ("10.01", 21), ("50", 11)])
    [(Decimal('21'), Decimal('20.02'), Decimal('4.20')), (Decimal('11'), Decimal('50.00'), Decimal('5.50'))]
    >>> vat_breakdown([("0.07", 21)] * 3), vat_breakdown([("0.07", 21)] * 3, per_line=True)
    ([(Decimal('21'), Decimal('0.21'), Decimal('0.04'))], [(Decimal('21'), Decimal('0.21'), Decimal('0.03'))])
    """
    nets: dict[Decimal, Decimal] = {}
    vats: dict[Decimal, Decimal] = {}
    for net, rate in lines:
        key = _dec(rate)  # 21 and Decimal("21.0") are equal, so they share a row
        nets[key] = nets.get(key, Decimal(0)) + _round(_dec(net))
        if per_line:
            vats[key] = vats.get(key, Decimal(0)) + vat_amount(net, rate)
    return [
        (rate, nets[rate], vats[rate] if per_line else vat_amount(nets[rate], rate))
        for rate in sorted(nets, reverse=True)
    ]
