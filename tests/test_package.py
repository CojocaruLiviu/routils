import importlib

import routils


def test_version():
    assert routils.__version__ == "0.8.0"


def test_all_exports_exist_and_are_callable():
    for name in routils.__all__:
        assert callable(getattr(routils, name)), name


def test_exports_are_the_submodule_functions():
    for name in routils.__all__:
        obj = getattr(routils, name)
        module = importlib.import_module(obj.__module__)
        assert getattr(module, name) is obj


def test_star_import():
    namespace: dict[str, object] = {}
    exec("from routils import *", namespace)
    assert set(routils.__all__) <= namespace.keys()


def test_usage_from_package():
    assert routils.is_valid_cnp("1800101221144")
    assert routils.amount_to_words(1, "EUR") == "un euro"


def test_new_in_0_5_0():
    assert routils.iban_bank_name("RO91BTRL01301205A12695XX") == "Banca Transilvania"
    assert routils.find_district("Cahul") == ("Cahul", "raion", "Cahul")


def test_new_exports_0_6():
    import datetime as dt

    assert routils.century(1859) == "secolul al XIX-lea"
    assert routils.percent_to_words("19%") == "nouăsprezece la sută"
    assert routils.legal_deadline(dt.date(2026, 12, 4), days=15) == dt.date(2026, 12, 21)
    assert routils.parse_relative_date("mâine", dt.date(2026, 12, 4)) == dt.date(2026, 12, 5)
    assert routils.cnp_sex("1800101221144") == "M"


def test_new_exports_0_7():
    import datetime as dt

    assert routils.words_to_number("o mie două sute") == 1200
    assert routils.fraction_to_words(3, 4) == "trei pătrimi"
    assert routils.county_seat("CS") == "Reșița"
    assert routils.format_stay(dt.date(2026, 12, 1), dt.date(2026, 12, 5)) == "5 zile / 4 nopți"
    assert routils.working_days_in_month(2026, 12) == 21


def test_new_exports_0_8():
    import datetime as dt
    from decimal import Decimal

    assert routils.parse_time("zece fără un sfert") == dt.time(9, 45)
    assert routils.age(dt.date(2016, 12, 10), dt.date(2026, 12, 4)) == 9
    assert routils.vat_breakdown([("100", 21)]) == [(Decimal("21"), Decimal("100.00"), Decimal("21.00"))]


def test_console_script_points_to_main():
    tomllib = __import__("pytest").importorskip("tomllib")
    from pathlib import Path

    from routils.__main__ import main

    project = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    module, _, function = project["scripts"]["routils"].partition(":")
    assert getattr(importlib.import_module(module), function) is main
    assert project["version"] == routils.__version__
