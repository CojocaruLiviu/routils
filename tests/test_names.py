import pytest

from routils.names import capitalize_name, initials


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
