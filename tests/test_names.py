import pytest

from routils.names import capitalize_name, initials, official_name, split_official_name


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("ION POPESCU", "Ion Popescu"),
        ("ion popescu", "Ion Popescu"),
        ("iOn PoPeScU", "Ion Popescu"),
        ("ANA-MARIA POPA", "Ana-Maria Popa"),
        ("ŞTEFAN ŢURCANU", "Ștefan Țurcanu"),
        ("ștefan țurcanu", "Ștefan Țurcanu"),
        ("  ion \t  popescu  ", "Ion Popescu"),
        ("MARIA DE LA VRANCEA", "Maria de la Vrancea"),
        ("DE LA VRANCEA MARIA", "De la Vrancea Maria"),
        ("LUDWIG VAN BEETHOVEN", "Ludwig van Beethoven"),
        ("SEAN O'BRIEN", "Sean O'Brien"),
        ("d’artagnan", "D’Artagnan"),
        ("", ""),
    ],
)
def test_capitalize_name(raw, expected):
    assert capitalize_name(raw) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Ion Popescu", "I.P."),
        ("ana-maria popa", "A.M.P."),
        ("Maria de la Vrancea", "M.V."),
        ("ștefan țurcanu", "Ș.Ț."),
        ("ion-", "I."),
        ("", ""),
    ],
)
def test_initials(raw, expected):
    assert initials(raw) == expected


@pytest.mark.parametrize(
    ("first", "last", "text"),
    [
        ("ion", "popescu-ionescu", "POPESCU-IONESCU Ion"),
        ("Ana  Maria", "ţurcanu", "ȚURCANU Ana Maria"),
        ("", "Popescu", "POPESCU"),
    ],
)
def test_official_name(first, last, text):
    assert official_name(first, last) == text


@pytest.mark.parametrize(
    ("text", "parts"),
    [
        ("POPESCU-IONESCU Ion", ("Ion", "Popescu-Ionescu")),
        ("POPESCU IONESCU maria", ("Maria", "Popescu Ionescu")),
        ("Ana Maria ȚURCANU", ("Ana Maria", "Țurcanu")),
        ("  POPESCU   Ion  ", ("Ion", "Popescu")),
        ("ŢURCANU Ştefan", ("Ștefan", "Țurcanu")),
        ("POPESCU ION", None),
        ("Ion Popescu", None),
        ("Ion POPESCU Maria", None),
        ("POPESCU Ion VASILE", None),
        ("", None),
    ],
)
def test_split_official_name(text, parts):
    assert split_official_name(text) == parts


def test_official_name_round_trip():
    assert split_official_name(official_name("ana maria", "popescu-ionescu")) == ("Ana Maria", "Popescu-Ionescu")
