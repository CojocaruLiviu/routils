import pytest

from routils.cnp import cnp_county
from routils.counties import COUNTIES, county_by_cnp_code, county_by_plate_code


def test_all_counties_present():
    assert len(COUNTIES) == 42
    assert len({plate for _, plate, _ in COUNTIES}) == 42
    assert len({code for code, _, _ in COUNTIES}) == 42


@pytest.mark.parametrize(
    "code, name",
    [(1, "Alba"), (12, "Cluj"), (40, "București"), (42, "București, Sectorul 2"), (52, "Giurgiu"), (53, None), (0, None)],
)
def test_by_cnp_code(code, name):
    assert county_by_cnp_code(code) == name


@pytest.mark.parametrize("code, name", [("CJ", "Cluj"), ("b", "București"), (" is ", "Iași"), ("XX", None), (None, None)])
def test_by_plate_code(code, name):
    assert county_by_plate_code(code) == name


@pytest.mark.parametrize(
    "cnp, county",
    [("1800101221144", "Iași"), ("2960229400011", "București"), ("7000229700016", "fără județ"), ("1800101221145", None)],
)
def test_cnp_county(cnp, county):
    assert cnp_county(cnp) == county
