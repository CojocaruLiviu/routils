import os
import subprocess
import sys

import pytest

from routils.__main__ import identify, main


def test_identify():
    assert identify("1800101221144") == ["CNP"]
    assert identify("MD24 AG00 0225 1000 1310 4168") == ["IBAN"]
    assert identify("RO14399840") == ["CUI"]
    assert "phone" in identify("069 123 456")
    assert identify("hello") == []


def test_check(capsys):
    assert main(["check", "1800101221144"]) == 0
    assert capsys.readouterr().out == "CNP\n"
    assert main(["check", "nope"]) == 1
    assert capsys.readouterr().out == "not a valid identifier\n"


def test_words(capsys):
    assert main(["words", "123.50"]) == 0
    assert capsys.readouterr().out == "o sută douăzeci și trei de lei și cincizeci de bani\n"
    main(["words", "1", "--currency", "EUR"])
    assert capsys.readouterr().out == "un euro\n"


def test_words_invalid():
    with pytest.raises(SystemExit) as exc:
        main(["words", "abc"])
    assert exc.value.code == 2


def test_translit(capsys):
    main(["translit", "Штефан", "чел", "Маре"])
    assert capsys.readouterr().out == "Ștefan cel Mare\n"


def test_python_m():
    out = subprocess.run(
        [sys.executable, "-m", "routils", "check", "RO14399840"],
        capture_output=True, text=True, encoding="utf-8", check=True,
        env={**os.environ, "PYTHONPATH": "src", "PYTHONIOENCODING": "utf-8"},
    )
    assert out.stdout.strip() == "CUI"
