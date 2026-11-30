"""Vehicle registration plates of Romania and Moldova (standard private plates).

* Romania: county prefix + 2 digits + 3 letters (``CJ 12 ABC``). București uses
  ``B`` with 2 or 3 digits (``B 123 ABC``). The letter group contains no ``Q``
  and does not start with ``I`` or ``O``.
* Moldova: 3 letters + 3 digits (``ABC 123``).

Temporary, diplomatic, military and government plates are not covered.
"""

import re

from routils.counties import county_by_plate_code

_RO_RE = re.compile(r"^([A-Z]{1,2})(\d{2,3})([A-Z]{3})$")
_MD_RE = re.compile(r"^([A-Z]{3})(\d{3})$")
_STRIP = re.compile(r"[\s\-]")


def _clean(value: object) -> str:
    return _STRIP.sub("", value).upper() if isinstance(value, str) else ""


def _parse_ro(plate: str) -> tuple[str, str, str] | None:
    match = _RO_RE.match(plate)
    if not match:
        return None
    county, digits, letters = match.groups()
    if county_by_plate_code(county) is None:
        return None
    if len(digits) == 3 and county != "B":
        return None
    if "Q" in letters or letters[0] in "IO":
        return None
    return county, digits, letters


def is_valid_plate(value: str, country: str | None = None) -> bool:
    """Return True for a standard RO or MD plate; restrict with ``country="RO"`` or ``"MD"``."""
    return plate_country(value) is not None and country in (None, plate_country(value))


def plate_country(value: str) -> str | None:
    """Return ``"RO"``, ``"MD"`` or None."""
    plate = _clean(value)
    if _parse_ro(plate):
        return "RO"
    if _MD_RE.match(plate):
        return "MD"
    return None


def format_plate(value: str) -> str:
    """Return the plate in its usual spaced form (``CJ 12 ABC``, ``ABC 123``); raise ValueError if invalid.

    >>> format_plate("b123abc")
    'B 123 ABC'
    >>> format_plate("kba123")
    'KBA 123'
    """
    plate = _clean(value)
    parts = _parse_ro(plate)
    if parts:
        return " ".join(parts)
    match = _MD_RE.match(plate)
    if match:
        return " ".join(match.groups())
    raise ValueError(f"not a valid plate: {value!r}")


def plate_county(value: str) -> str | None:
    """Return the Romanian county of a RO plate (``"Cluj"`` for ``CJ 12 ABC``), else None.

    >>> plate_county("CJ 10 XYZ")
    'Cluj'
    """
    parts = _parse_ro(_clean(value))
    return county_by_plate_code(parts[0]) if parts else None
