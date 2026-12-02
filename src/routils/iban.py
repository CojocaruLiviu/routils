"""IBAN validation with extra checks for Moldovan and Romanian accounts.

The generic check (ISO 13616): move the first four characters to the end,
replace letters with numbers (A=10 ... Z=35) and the result modulo 97 must be 1.
"""

import re

# Lengths for the countries this package focuses on, plus common neighbours.
IBAN_LENGTHS = {
    "MD": 24,
    "RO": 24,
    "UA": 29,
    "BG": 22,
    "HU": 28,
    "DE": 22,
    "IT": 27,
    "FR": 27,
    "PL": 28,
    "TR": 26,
    "GB": 22,
}

# Romanian bank codes (IBAN characters 5-8, the first four letters of the BIC).
RO_BANKS = {
    "BACX": "UniCredit Bank",
    "BRDE": "BRD - Groupe Société Générale",
    "BREL": "Libra Internet Bank",
    "BTRL": "Banca Transilvania",
    "CARP": "Patria Bank",
    "CECE": "CEC Bank",
    "INGB": "ING Bank",
    "NBOR": "Banca Națională a României",
    "OTPV": "OTP Bank România",
    "PIRB": "First Bank",
    "RNCB": "Banca Comercială Română",
    "RZBR": "Raiffeisen Bank",
    "TREZ": "Trezoreria Statului",
    "WBAN": "Intesa Sanpaolo Bank România",
}

# Moldovan bank codes: the first two characters of the BBAN (IBAN characters 5-6).
MD_BANKS = {
    "AG": "Moldova Agroindbank (maib)",
    "EN": "Energbank",
    "EX": "EXIMBANK",
    "FT": "FinComBank",
    "ML": "Moldindconbank",
    "MO": "OTP Bank",
    "VI": "Victoriabank",
}

_SHAPE = re.compile(r"^[A-Z]{2}[0-9]{2}[A-Z0-9]+$")


def compact_iban(value: str) -> str:
    """Remove spaces and dashes and uppercase the IBAN."""
    return re.sub(r"[\s-]", "", value).upper()


def format_iban(value: str) -> str:
    """Return the IBAN in groups of four characters, e.g. ``MD24 AG00 ...``.

    >>> format_iban("md24ag000225100013104168")
    'MD24 AG00 0225 1000 1310 4168'
    """
    iban = compact_iban(value)
    return " ".join(iban[i:i + 4] for i in range(0, len(iban), 4))


def _mod97(iban: str) -> int:
    rearranged = iban[4:] + iban[:4]
    return int("".join(str(int(ch, 36)) for ch in rearranged)) % 97


def is_valid_iban(value: str) -> bool:
    """Return True if ``value`` is a valid IBAN.

    Countries listed in ``IBAN_LENGTHS`` must also have the right length;
    other countries only get the shape and mod-97 checks.
    """
    if not isinstance(value, str):
        return False
    iban = compact_iban(value)
    if not _SHAPE.match(iban) or not 15 <= len(iban) <= 34:
        return False
    expected = IBAN_LENGTHS.get(iban[:2])
    if expected is not None and len(iban) != expected:
        return False
    return _mod97(iban) == 1


def iban_bank_code(value: str) -> str:
    """Return the bank code for MD and RO IBANs (characters 5-8, e.g. ``AG00``, ``BTRL``)."""
    iban = compact_iban(value)
    if iban[:2] not in ("MD", "RO"):
        raise ValueError("bank code extraction is only supported for MD and RO IBANs")
    return iban[4:8]


def iban_check_digits(country: str, bban: str) -> str:
    """Return the two ISO 13616 check digits for ``country`` + ``bban``.

    >>> iban_check_digits("MD", "AG000225100013104168")
    '24'
    """
    if not isinstance(country, str) or not re.fullmatch(r"[A-Za-z]{2}", country):
        raise ValueError("country must be two letters")
    bban = compact_iban(bban)
    if not re.fullmatch(r"[A-Z0-9]{1,30}", bban):
        raise ValueError("BBAN must contain 1 to 30 letters or digits")
    return f"{98 - _mod97(country.upper() + '00' + bban):02d}"


def make_iban(country: str, bban: str) -> str:
    """Build a full IBAN from a country code and a BBAN (bank code + account).

    Handy for test fixtures and for completing account numbers that were
    stored without the ``CCkk`` prefix. The length is checked for countries in
    :data:`IBAN_LENGTHS`.

    >>> make_iban("ro", "BTRL 0130 1205 A126 95XX")
    'RO91BTRL01301205A12695XX'
    """
    digits = iban_check_digits(country, bban)
    iban = country.upper() + digits + compact_iban(bban)
    if not is_valid_iban(iban):
        raise ValueError(f"wrong length for a {country.upper()} IBAN: {len(iban)}")
    return iban


def iban_bank_name(value: str) -> str | None:
    """Return the bank name for a valid IBAN whose bank code is known, else None.

    >>> iban_bank_name("RO66 BACX 0000 0012 3456 7890")
    'UniCredit Bank'
    >>> iban_bank_name("MD24AG000225100013104168")
    'Moldova Agroindbank (maib)'
    """
    if not is_valid_iban(value):
        return None
    iban = compact_iban(value)
    if iban[:2] == "RO":
        return RO_BANKS.get(iban[4:8])
    if iban[:2] == "MD":
        return MD_BANKS.get(iban[4:6])
    return None
