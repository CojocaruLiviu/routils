import pytest

from routils.districts import DISTRICTS, district_seat, find_district


def test_counts():
    kinds = [kind for _, kind, _ in DISTRICTS]
    assert kinds.count("raion") == 32
    assert kinds.count("municipiu") == 3
    assert kinds.count("UTA") == 1
    assert len({name for name, _, _ in DISTRICTS}) == len(DISTRICTS)


@pytest.mark.parametrize("entry", DISTRICTS)
def test_every_name_finds_itself(entry):
    assert find_district(entry[0]) == entry


@pytest.mark.parametrize(
    "query, name",
    [
        ("Hâncești", "Hîncești"),
        ("hincesti", "Hîncești"),
        ("Hancesti", "Hîncești"),
        ("Rascani", "Rîșcani"),
        ("Sangerei", "Sîngerei"),
        ("RÂȘCANI", "Rîșcani"),
        ("Ştefan Vodă", "Ștefan Vodă"),  # cedilla
        ("stefan-voda", "Ștefan Vodă"),
        ("raionul Anenii  Noi", "Anenii Noi"),
        ("r-nul Soroca", "Soroca"),
        ("r. Orhei", "Orhei"),
        ("municipiul Chisinau", "Chișinău"),
        ("mun. Bălți", "Bălți"),
        ("UTA Găgăuzia", "Găgăuzia"),
    ],
)
def test_find_variants(query, name):
    entry = find_district(query)
    assert entry is not None and entry[0] == name


@pytest.mark.parametrize("query", ["", "Iași", "Tiraspol", None, 12])
def test_unknown(query):
    assert find_district(query) is None


@pytest.mark.parametrize(
    "query, seat", [("Dubăsari", "Cocieri"), ("Găgăuzia", "Comrat"), ("Cahul", "Cahul"), ("nowhere", None)]
)
def test_seat(query, seat):
    assert district_seat(query) == seat
