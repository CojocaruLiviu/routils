"""Utilities for Romanian and Moldovan data.

The most used functions are available directly from the package::

    from routils import is_valid_cnp, amount_to_words, cyrillic_to_latin, legal_deadline

Everything else lives in the submodules (``routils.iban``, ``routils.vat``, ...).
"""

from routils.cnp import cnp_age, cnp_birth_date, cnp_county, cnp_sex, is_valid_cnp
from routils.counties import county_seat, find_county
from routils.cui import is_valid_cui
from routils.cyrillic import cyrillic_to_latin
from routils.dates import (
    age,
    format_date,
    format_date_range,
    parse_date,
    parse_relative_date,
    parse_time,
    time_to_words,
)
from routils.deadlines import legal_deadline
from routils.diacritics import fix_mojibake, normalize_diacritics, strip_diacritics
from routils.districts import find_district
from routils.durations import format_duration, format_stay, parse_duration
from routils.fraction import fraction_to_words
from routils.holidays import holidays_between, is_holiday, next_holiday
from routils.iban import format_iban, iban_bank_name, is_valid_iban, make_iban
from routils.idno import is_valid_idno
from routils.idnp import is_valid_idnp
from routils.money import amount_in_full, amount_to_words, format_amount, parse_amount, split_amount
from routils.names import capitalize_name, official_name
from routils.numbers import decimal_to_words, number_to_words, percent_to_words, words_to_number
from routils.ordinals import ordinal
from routils.phone import format_phone, normalize_phone
from routils.plates import format_plate, is_valid_plate
from routils.plural import count_noun
from routils.postal import is_valid_postal_code, normalize_postal_code, postal_county
from routils.roman import century, from_roman, to_roman
from routils.slugs import slugify
from routils.vat import add_vat, split_gross, vat_amount, vat_breakdown
from routils.workdays import add_working_days, is_working_day, working_days_between, working_days_in_month

__version__ = "0.7.0"

__all__ = [
    "add_vat",
    "add_working_days",
    "age",
    "amount_in_full",
    "amount_to_words",
    "capitalize_name",
    "century",
    "cnp_age",
    "cnp_birth_date",
    "cnp_county",
    "cnp_sex",
    "count_noun",
    "county_seat",
    "cyrillic_to_latin",
    "decimal_to_words",
    "find_county",
    "find_district",
    "fix_mojibake",
    "format_amount",
    "format_date",
    "format_date_range",
    "format_duration",
    "format_iban",
    "format_phone",
    "format_plate",
    "format_stay",
    "fraction_to_words",
    "from_roman",
    "holidays_between",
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
    "legal_deadline",
    "make_iban",
    "next_holiday",
    "normalize_diacritics",
    "normalize_phone",
    "normalize_postal_code",
    "number_to_words",
    "official_name",
    "ordinal",
    "parse_amount",
    "parse_date",
    "parse_duration",
    "parse_relative_date",
    "parse_time",
    "percent_to_words",
    "postal_county",
    "slugify",
    "split_amount",
    "split_gross",
    "strip_diacritics",
    "time_to_words",
    "to_roman",
    "vat_amount",
    "vat_breakdown",
    "words_to_number",
    "working_days_between",
    "working_days_in_month",
]
