"""Utilities for Romanian and Moldovan data.

The most used functions are available directly from the package::

    from routils import is_valid_cnp, amount_to_words, cyrillic_to_latin

Everything else lives in the submodules (``routils.iban``, ``routils.vat``, ...).
"""

from routils.cnp import cnp_birth_date, cnp_county, is_valid_cnp
from routils.cui import is_valid_cui
from routils.cyrillic import cyrillic_to_latin
from routils.dates import format_date, parse_date, time_to_words
from routils.diacritics import fix_mojibake, normalize_diacritics, strip_diacritics
from routils.districts import find_district
from routils.durations import format_duration, parse_duration
from routils.holidays import is_holiday
from routils.iban import format_iban, iban_bank_name, is_valid_iban, make_iban
from routils.idno import is_valid_idno
from routils.idnp import is_valid_idnp
from routils.money import amount_in_full, amount_to_words, format_amount, parse_amount
from routils.names import capitalize_name
from routils.numbers import number_to_words
from routils.ordinals import ordinal
from routils.phone import format_phone, normalize_phone
from routils.plates import format_plate, is_valid_plate
from routils.plural import count_noun
from routils.postal import is_valid_postal_code, normalize_postal_code
from routils.slugs import slugify
from routils.vat import add_vat, split_gross, vat_amount
from routils.workdays import add_working_days, is_working_day, working_days_between

__version__ = "0.5.0"

__all__ = [
    "add_vat",
    "add_working_days",
    "amount_in_full",
    "amount_to_words",
    "capitalize_name",
    "cnp_birth_date",
    "cnp_county",
    "count_noun",
    "cyrillic_to_latin",
    "find_district",
    "fix_mojibake",
    "format_amount",
    "format_date",
    "format_duration",
    "format_iban",
    "format_phone",
    "format_plate",
    "iban_bank_name",
    "is_holiday",
    "is_valid_cnp",
    "is_valid_cui",
    "is_valid_iban",
    "is_valid_idno",
    "is_valid_idnp",
    "is_valid_plate",
    "is_valid_postal_code",
    "is_working_day",
    "make_iban",
    "normalize_diacritics",
    "normalize_phone",
    "normalize_postal_code",
    "number_to_words",
    "ordinal",
    "parse_amount",
    "parse_date",
    "parse_duration",
    "slugify",
    "split_gross",
    "strip_diacritics",
    "time_to_words",
    "vat_amount",
    "working_days_between",
]
