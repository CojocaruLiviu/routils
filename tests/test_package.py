import importlib

import routils


def test_version():
    assert routils.__version__ == "0.2.0"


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
