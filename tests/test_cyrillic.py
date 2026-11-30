import pytest

from routils.cyrillic import cyrillic_to_latin


@pytest.mark.parametrize(
    ("cyr", "lat"),
    [
        ("Кишинэу", "Chișinău"),
        ("Бэлць", "Bălți"),
        ("Ӂурӂулешть", "Giurgiulești"),
        ("Штефан чел Маре", "Ștefan cel Mare"),
        ("Република Молдова", "Republica Moldova"),
        ("чинч", "cinci"),
        ("кынд", "când"),
        ("ынтре", "între"),
        ("лупь", "lupi"),
        ("ункь", "unchi"),
        ("кяр", "chiar"),
        ("мя", "mea"),
        ("ачя", "acea"),
        ("ӂеографие", "geografie"),
        ("гиндиря", "ghindirea"),
        ("кыцьва", "câțiva"),
        ("еу", "eu"),
        ("ЖУРНАЛ", "JURNAL"),
        ("Ангел", "Anghel"),
        ("ұ", "ұ"),
    ],
)
def test_words(cyr, lat):
    assert cyrillic_to_latin(cyr) == lat


def test_mixed_text_is_kept():
    assert cyrillic_to_latin("Ул. Пушкин 12, MD-2001") == "Ul. Pușchin 12, MD-2001"
    assert cyrillic_to_latin("") == ""


def test_type_error():
    with pytest.raises(TypeError):
        cyrillic_to_latin(None)
