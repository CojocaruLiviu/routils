import pytest

from routils import money
from routils.plural import count_noun


@pytest.mark.parametrize(
    ("n", "gender", "expected"),
    [
        (0, "f", "zero ore"),
        (1, "f", "o oră"),
        (2, "f", "două ore"),
        (12, "f", "douăsprezece ore"),
        (19, "f", "nouăsprezece ore"),
        (20, "f", "douăzeci de ore"),
        (21, "f", "douăzeci și una de ore"),
        (100, "f", "o sută de ore"),
        (101, "f", "o sută una ore"),
    ],
)
def test_words(n, gender, expected):
    assert count_noun(n, "oră", "ore", gender) == expected


@pytest.mark.parametrize(
    ("n", "expected"),
    [(0, "0 lei"), (1, "1 leu"), (2, "2 lei"), (19, "19 lei"), (20, "20 de lei"), (105, "105 lei"), (1000, "1000 de lei")],
)
def test_digits(n, expected):
    assert count_noun(n, "leu", "lei", digits=True) == expected


def test_masculine_and_neuter_one():
    assert count_noun(1, "leu", "lei") == "un leu"
    assert count_noun(1, "an", "ani", "n") == "un an"


def test_money_reexport():
    assert money.count_noun is count_noun


@pytest.mark.parametrize("n", [1.0, "2", True, None])
def test_type_error(n):
    with pytest.raises(TypeError):
        count_noun(n, "leu", "lei")


def test_bad_gender():
    with pytest.raises(ValueError):
        count_noun(2, "leu", "lei", "x")
