import pytest

from routils.iban import (
    MD_BANKS,
    RO_BANKS,
    compact_iban,
    format_iban,
    iban_bank_code,
    iban_bank_name,
    iban_check_digits,
    is_valid_iban,
    make_iban,
)

# Example IBANs published in the IBAN registry / by banks for documentation.
VALID = [
    "MD24AG000225100013104168",
    "RO49AAAA1B31007593840000",
    "DE89370400440532013000",
    "GB29NWBK60161331926819",
    "md24 ag00 0225 1000 1310 4168",
]


@pytest.mark.parametrize("value", VALID)
def test_valid(value):
    assert is_valid_iban(value)


@pytest.mark.parametrize(
    "value",
    [
        "MD24AG000225100013104169",  # wrong checksum
        "MD24AG00022510001310416",  # too short for MD
        "RO49AAAA1B310075938400001",  # too long for RO
        "XX",
        "1234AG000225100013104168",
        None,
    ],
)
def test_invalid(value):
    assert not is_valid_iban(value)


def test_compact_and_format():
    assert compact_iban("ro49 aaaa-1b31 0075 9384 0000") == "RO49AAAA1B31007593840000"
    assert format_iban("RO49AAAA1B31007593840000") == "RO49 AAAA 1B31 0075 9384 0000"


def test_bank_code():
    assert iban_bank_code("MD24AG000225100013104168") == "AG00"
    assert iban_bank_code("RO49AAAA1B31007593840000") == "AAAA"
    with pytest.raises(ValueError):
        iban_bank_code("DE89370400440532013000")


@pytest.mark.parametrize(
    "iban",
    ["MD24AG000225100013104168", "RO49AAAA1B31007593840000", "DE89370400440532013000", "GB82WEST12345698765432"],
)
def test_make_iban_round_trip(iban):
    assert iban_check_digits(iban[:2], iban[4:]) == iban[2:4]
    assert make_iban(iban[:2].lower(), format_iban(iban[4:])) == iban


def test_make_iban_errors():
    with pytest.raises(ValueError):
        make_iban("MD", "AG00022510001310416")  # one digit short
    with pytest.raises(ValueError):
        iban_check_digits("M1", "AG000225100013104168")
    with pytest.raises(ValueError):
        iban_check_digits("MD", "AG00/0225")
    with pytest.raises(ValueError):
        iban_check_digits("MD", "")


@pytest.mark.parametrize(
    "iban, bank",
    [
        ("RO66BACX0000001234567890", "UniCredit Bank"),
        ("ro91 btrl 0130 1205 a126 95xx", "Banca Transilvania"),
        ("RO49AAAA1B31007593840000", None),  # unknown bank code
        ("RO66BACX0000001234567891", None),  # bad check digits
        ("DE89370400440532013000", None),  # bank names only for MD and RO
        ("", None),
    ],
)
def test_bank_name_ro(iban, bank):
    assert iban_bank_name(iban) == bank


def test_every_ro_bank_code_is_four_letters():
    for code, name in RO_BANKS.items():
        assert len(code) == 4 and code.isalpha() and code.isupper(), code
        assert iban_bank_name(make_iban("RO", code + "0000001234567890")) == name


@pytest.mark.parametrize(
    "iban, bank",
    [
        ("MD24AG000225100013104168", "Moldova Agroindbank (maib)"),
        ("MD24 AG00 0225 1000 1310 4169", None),  # bad check digits
    ],
)
def test_bank_name_md(iban, bank):
    assert iban_bank_name(iban) == bank


def test_every_md_bank_code():
    for code, name in MD_BANKS.items():
        assert len(code) == 2 and code.isalpha() and code.isupper(), code
        assert iban_bank_name(make_iban("MD", code + "000225100013104168")) == name
    assert iban_bank_name(make_iban("MD", "ZZ000225100013104168")) is None
