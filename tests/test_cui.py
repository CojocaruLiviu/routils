import pytest

from routils.cui import cui_check_digit, is_valid_cui, make_cui, normalize_cui


@pytest.mark.parametrize("value", ["14399840", "RO14399840", "ro 1439 9840", "1590082", "18547290"])
def test_valid(value):
    assert is_valid_cui(value)


@pytest.mark.parametrize("value", ["14399841", "1590083", "1", "12345678901", "RO", "RO12A4", "", None, 14399840])
def test_invalid(value):
    assert not is_valid_cui(value)


def test_check_digit():
    assert cui_check_digit("1439984") == 0
    assert cui_check_digit("159008") == 2


def test_check_digit_rejects_bad_input():
    with pytest.raises(ValueError):
        cui_check_digit("1234567890")
    with pytest.raises(ValueError):
        cui_check_digit("12a")


def test_normalize():
    assert normalize_cui(" RO 14399840 ") == "14399840"
    with pytest.raises(TypeError):
        normalize_cui(14399840)


@pytest.mark.parametrize(("body", "cui"), [(1439984, "14399840"), ("1439984", "14399840"), ("143 9984", "14399840"), (1, "19")])
def test_make_cui(body, cui):
    assert make_cui(body) == cui
    assert is_valid_cui(cui)


def test_make_cui_always_valid():
    assert all(is_valid_cui(make_cui(n)) for n in range(1, 100_000, 37))


@pytest.mark.parametrize("body", ["", "0123", "12a", "1234567890", -5])
def test_make_cui_invalid(body):
    with pytest.raises(ValueError):
        make_cui(body)


@pytest.mark.parametrize("body", [True, 1.5, None])
def test_make_cui_type(body):
    with pytest.raises(TypeError):
        make_cui(body)
