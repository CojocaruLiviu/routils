import pytest

from routils.idnp import idnp_check_digit, is_valid_idnp, make_idnp, make_md_code


@pytest.mark.parametrize("value", ["2002000000008", "0987654321014", "2003040506073", "2002 0000 0000 8"])
def test_valid(value):
    assert is_valid_idnp(value)


@pytest.mark.parametrize(
    "value",
    ["2002000000009", "200200000000", "20020000000080", "200200000000A", "", None, 2002000000008],
)
def test_invalid(value):
    assert not is_valid_idnp(value)


def test_check_digit():
    # 2*7 + 2*7 = 28 -> 8
    assert idnp_check_digit("200200000000") == 8


def test_check_digit_rejects_bad_input():
    with pytest.raises(ValueError):
        idnp_check_digit("123")


def test_make_idnp():
    assert make_idnp() == "200200000001" + str(idnp_check_digit("200200000001"))
    assert make_idnp(2002, 0, 9) == "2002000000097"
    for year, office, serial in [(1990, 0, 0), (2026, 999, 99999), (2015, 123, 4567)]:
        code = make_idnp(year, office, serial)
        assert is_valid_idnp(code) and code[1:4] == f"{year % 1000:03d}" and code[0] == "2"


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (("3", 2002, 0, 1), "kind"),
        (("2", 1989, 0, 1), "year"),
        (("2", 3000, 0, 1), "year"),
        (("2", 2002, 1000, 1), "office"),
        (("2", 2002, -1, 1), "office"),
        (("2", 2002, 0, 100000), "serial"),
    ],
)
def test_make_md_code_errors(args, message):
    with pytest.raises(ValueError, match=message):
        make_md_code(*args)
