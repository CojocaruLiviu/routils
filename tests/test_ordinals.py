import pytest

from routils.ordinals import ordinal


@pytest.mark.parametrize(
    ("n", "masculine", "feminine"),
    [
        (1, "primul", "prima"),
        (2, "al doilea", "a doua"),
        (3, "al treilea", "a treia"),
        (4, "al patrulea", "a patra"),
        (5, "al cincilea", "a cincea"),
        (6, "al șaselea", "a șasea"),
        (7, "al șaptelea", "a șaptea"),
        (8, "al optulea", "a opta"),
        (9, "al nouălea", "a noua"),
        (10, "al zecelea", "a zecea"),
        (11, "al unsprezecelea", "a unsprezecea"),
        (12, "al doisprezecelea", "a douăsprezecea"),
        (20, "al douăzecilea", "a douăzecea"),
        (21, "al douăzeci și unulea", "a douăzeci și una"),
        (22, "al douăzeci și doilea", "a douăzeci și doua"),
        (38, "al treizeci și optulea", "a treizeci și opta"),
        (100, "al o sutălea", "a o suta"),
        (101, "al o sută unulea", "a o sută una"),
        (200, "al două sutelea", "a două suta"),
        (1000, "al o miilea", "a o mia"),
        (2000, "al două miilea", "a două mia"),
        (2026, "al două mii douăzeci și șaselea", "a două mii douăzeci și șasea"),
    ],
)
def test_words(n, masculine, feminine):
    assert ordinal(n) == masculine
    assert ordinal(n, "n") == masculine
    assert ordinal(n, "f") == feminine


@pytest.mark.parametrize(
    ("n", "gender", "expected"),
    [(1, "m", "primul"), (1, "f", "prima"), (2, "m", "al 2-lea"), (2, "f", "a 2-a"), (21, "n", "al 21-lea")],
)
def test_digits(n, gender, expected):
    assert ordinal(n, gender, digits=True) == expected


@pytest.mark.parametrize("n", [0, -3, 1_000_000])
def test_range(n):
    with pytest.raises(ValueError):
        ordinal(n)


@pytest.mark.parametrize("n", [2.0, "2", True, None])
def test_type(n):
    with pytest.raises(TypeError):
        ordinal(n)


def test_bad_gender():
    with pytest.raises(ValueError):
        ordinal(2, "x")
