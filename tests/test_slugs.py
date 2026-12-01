import pytest

from routils.slugs import slugify


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Ștefan cel Mare și Sfânt, nr. 12", "stefan-cel-mare-si-sfant-nr-12"),
        ("ŞOSEAUA ŢIGĂNEŞTI", "soseaua-tiganesti"),
        ("  --Hello,   World!--  ", "hello-world"),
        ("Кишинэу", "chisinau"),
        ("Ӂурӂулешть – Кахул", "giurgiulesti-cahul"),
        ("Factura #2026/001.pdf", "factura-2026-001-pdf"),
        ("", ""),
        ("!!!", ""),
    ],
)
def test_slugify(text, expected):
    assert slugify(text) == expected


def test_separator():
    assert slugify("Anul Nou 2027", "_") == "anul_nou_2027"
    assert slugify("a.b c", ".") == "a.b.c"


@pytest.mark.parametrize(
    ("max_length", "expected"),
    [
        (100, "raport-anual-venituri"),
        (21, "raport-anual-venituri"),
        (12, "raport-anual"),  # the cut falls exactly on a separator
        (15, "raport-anual"),  # never split "venituri"
        (6, "raport"),
        (4, "rapo"),  # first word alone is longer than the limit
    ],
)
def test_max_length(max_length, expected):
    assert slugify("Raport anual: venituri", max_length=max_length) == expected


@pytest.mark.parametrize("separator", ["", "--", "a", "1"])
def test_bad_separator(separator):
    with pytest.raises(ValueError):
        slugify("x", separator)


@pytest.mark.parametrize("max_length", [0, -1])
def test_bad_max_length(max_length):
    with pytest.raises(ValueError):
        slugify("x", max_length=max_length)
