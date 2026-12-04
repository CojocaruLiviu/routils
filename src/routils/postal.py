"""Postal codes of Romania and Moldova.

* Romania: 6 digits (``400001``, Cluj-Napoca). The first two digits give the
  county (:func:`postal_county`): ``01``-``06`` are the sectors of București,
  ``07`` is Ilfov and ``08`` Giurgiu.
* Moldova: ``MD-`` followed by 4 digits, the first one between 2 and 7
  (``MD-2001``, Chișinău). The ``MD`` prefix is optional on input.
"""

import re

from routils.counties import county_by_plate_code

_MD_RE = re.compile(r"^(?:MD)?-?([2-7]\d{3})$")
_RO_RE = re.compile(r"^(?:RO)?-?(\d{6})$")


def normalize_postal_code(value: str, country: str | None = None) -> str | None:
    """Return ``"400001"`` or ``"MD-2001"``; None if invalid.

    A bare 4-digit code is treated as Moldovan. Pass ``country`` to require one country.
    """
    if not isinstance(value, str):
        return None
    code = re.sub(r"\s", "", value).upper()
    match = _RO_RE.match(code)
    if match and country in (None, "RO"):
        return match[1]
    match = _MD_RE.match(code)
    if match and country in (None, "MD"):
        return f"MD-{match[1]}"
    return None


def is_valid_postal_code(value: str, country: str | None = None) -> bool:
    """Return True if ``value`` is a RO or MD postal code (optionally of ``country``)."""
    return normalize_postal_code(value, country) is not None


def bucharest_sector(value: str) -> int | None:
    """Return the București sector (1-6) of a Romanian postal code, or None.

    >>> bucharest_sector("030167")
    3
    """
    code = normalize_postal_code(value, "RO")
    if code and code[0] == "0" and "1" <= code[1] <= "6":
        return int(code[1])
    return None


# First two digits of a Romanian postal code -> plate code of the county.
_RO_PREFIX = {
    "07": "IF", "08": "GR",
    "10": "PH", "11": "AG", "12": "BZ", "13": "DB", "14": "TR",
    "20": "DJ", "21": "GJ", "22": "MH", "23": "OT", "24": "VL",
    "30": "TM", "31": "AR", "32": "CS", "33": "HD",
    "40": "CJ", "41": "BH", "42": "BN", "43": "MM", "44": "SM", "45": "SJ",
    "50": "BV", "51": "AB", "52": "CV", "53": "HR", "54": "MS", "55": "SB",
    "60": "BC", "61": "NT", "62": "VN",
    "70": "IS", "71": "BT", "72": "SV", "73": "VS",
    "80": "GL", "81": "BR", "82": "TL",
    "90": "CT", "91": "CL", "92": "IL",
}


def postal_county(value: str) -> str | None:
    """Return the Romanian county of a postal code, from its first two digits.

    >>> postal_county("400001")
    'Cluj'
    >>> postal_county("030167")
    'București'
    """
    code = normalize_postal_code(value, "RO")
    if code is None:
        return None
    if code[0] == "0" and "1" <= code[1] <= "6":
        return "București"
    plate = _RO_PREFIX.get(code[:2])
    return county_by_plate_code(plate) if plate else None
