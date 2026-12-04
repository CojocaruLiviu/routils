import datetime as dt
import io
import os
import subprocess
import sys

import pytest

from routils.__main__ import identify, main
from routils.cnp import cnp_check_digit, make_cnp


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


def test_holidays(capsys):
    assert main(["holidays", "2027", "--country", "md"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 13
    assert lines[0] == "2027-01-01  vineri    Anul Nou"
    assert lines[6] == "2027-05-03  luni      Paștele"


@pytest.mark.parametrize("argv", [["holidays", "2016"], ["holidays", "2026", "--country", "UA"]])
def test_holidays_invalid(argv):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2


def test_workdays(capsys):
    assert main(["workdays", "1.12.2026", "2026-12-31"]) == 0
    assert capsys.readouterr().out.split() == ["21"]
    main(["workdays", "1 decembrie 2026", "31 decembrie 2026", "--country", "MD"])
    assert capsys.readouterr().out.split() == ["22"]


@pytest.mark.parametrize("argv", [["workdays", "ieri", "2026-12-31"], ["workdays", "2026-12-31", "2026-12-01"]])
def test_workdays_invalid(argv):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2


def test_ordinal(capsys):
    main(["ordinal", "2"])
    main(["ordinal", "2", "--gender", "f"])
    main(["ordinal", "21", "--digits"])
    assert capsys.readouterr().out.splitlines() == ["al doilea", "a doua", "al 21-lea"]


def test_ordinal_invalid():
    with pytest.raises(SystemExit) as exc:
        main(["ordinal", "0"])
    assert exc.value.code == 2


def test_python_m():
    out = subprocess.run(
        [sys.executable, "-m", "routils", "check", "RO14399840"],
        capture_output=True, text=True, encoding="utf-8", check=True,
        env={**os.environ, "PYTHONPATH": "src", "PYTHONIOENCODING": "utf-8"},
    )
    assert out.stdout.strip() == "CUI"


def test_vat(capsys):
    assert main(["vat", "100"]) == 0
    assert capsys.readouterr().out.split() == ["net:", "100,00", "TVA", "21%:", "21,00", "total:", "121,00"]
    main(["vat", "121", "--gross"])
    assert capsys.readouterr().out.split()[1::2][:1] == ["100,00"]
    main(["vat", "1.234,5", "--country", "md", "--reduced"])
    assert capsys.readouterr().out.split() == ["net:", "1.234,50", "TVA", "8%:", "98,76", "total:", "1.333,26"]
    main(["vat", "50", "--rate", "9,5"])
    assert "TVA 9,5%:" in capsys.readouterr().out


@pytest.mark.parametrize(
    "argv",
    [["vat", "abc"], ["vat", "1", "--rate", "-2"], ["vat", "1", "--rate", "x"], ["vat", "1", "--reduced", "--rate", "5"]],
)
def test_vat_invalid(argv):
    with pytest.raises(SystemExit):
        main(argv)


def test_slug(capsys):
    main(["slug", "Ștefan", "cel", "Mare", "și", "Sfânt"])
    main(["slug", "Raport anual: venituri", "--separator", "_", "--max-length", "12"])
    assert capsys.readouterr().out.splitlines() == ["stefan-cel-mare-si-sfant", "raport_anual"]


def test_name(capsys):
    main(["name", "ION", "POPESCU-IONESCU"])
    main(["name", "maria de la vrancea", "--initials"])
    assert capsys.readouterr().out.splitlines() == ["Ion Popescu-Ionescu", "M.V."]


@pytest.mark.parametrize(
    "value, out",
    [
        ("RO91 BTRL 0130 1205 A126 95XX", "IBAN (Banca Transilvania)"),
        ("MD24AG000225100013104168", "IBAN (Moldova Agroindbank (maib))"),
        ("RO49AAAA1B31007593840000", "IBAN"),
    ],
)
def test_check_iban_bank(capsys, value, out):
    assert main(["check", value]) == 0
    assert capsys.readouterr().out.strip() == out


def test_district(capsys):
    assert main(["district", "raionul", "dubasari"]) == 0
    assert capsys.readouterr().out.strip() == "raion Dubăsari, centru: Cocieri"
    assert main(["district", "Iași"]) == 1
    assert capsys.readouterr().out.strip() == "unknown district"
    assert main(["district"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 36 and lines[-1].split() == ["Găgăuzia", "UTA", "Comrat"]


def test_cp1252_stdout_is_switched_to_utf8(monkeypatch):
    raw = io.BytesIO()
    stream = io.TextIOWrapper(raw, encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", stream)
    assert main(["translit", "Кишинэу"]) == 0
    stream.flush()
    assert raw.getvalue().decode("utf-8").strip() == "Chișinău"


def test_utf8_stdout_left_alone(monkeypatch):
    stream = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
    monkeypatch.setattr(sys, "stdout", stream)
    main(["slug", "x"])
    assert stream.encoding == "utf-8"


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["duration", "1h30m"], "1 oră și 30 de minute (5400 s)"),
        (["duration", "5400"], "1 oră și 30 de minute (5400 s)"),
        (["duration", "2", "ore", "și", "5", "minute", "--words"], "două ore și cinci minute (7500 s)"),
        (["duration", "0:00:00"], "0 secunde (0 s)"),
    ],
)
def test_duration(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


def test_duration_invalid():
    with pytest.raises(SystemExit):
        main(["duration", "mâine"])


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["iban", "md24ag000225100013104168"], "MD24 AG00 0225 1000 1310 4168  (Moldova Agroindbank (maib))"),
        (["iban", "RO91", "BTRL", "0130", "1205", "A126", "95XX"], "RO91 BTRL 0130 1205 A126 95XX  (Banca Transilvania)"),
        (["iban", "--make", "ro", "BTRL01301205A12695XX"], "RO91 BTRL 0130 1205 A126 95XX  (Banca Transilvania)"),
        (["iban", "DE89370400440532013000"], "DE89 3704 0044 0532 0130 00"),
    ],
)
def test_iban(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


def test_iban_invalid(capsys):
    assert main(["iban", "MD25AG000225100013104168"]) == 1
    assert capsys.readouterr().out.strip() == "invalid IBAN"
    with pytest.raises(SystemExit):
        main(["iban", "--make", "RO", "BTRL0130"])


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["deadline", "4.12.2026", "--days", "15"], "luni, 21 decembrie 2026"),
        (["deadline", "2026-12-04", "--days", "10", "--procedural"], "marți, 15 decembrie 2026"),
        (["deadline", "20 noiembrie 2026", "--days", "10", "--country", "md"], "luni, 30 noiembrie 2026"),
        (["deadline", "31.01.2026", "--months", "1"], "luni, 2 martie 2026"),
    ],
)
def test_deadline(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


@pytest.mark.parametrize("argv", [["deadline", "mâine", "--days", "3"], ["deadline", "1.12.2026"], ["deadline", "1.12.2026", "--days", "-2"]])
def test_deadline_invalid(argv):
    with pytest.raises(SystemExit):
        main(argv)


def test_cnp(capsys):
    assert main(["cnp", "2960229460013"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("născut: 29 februarie 1996 (") and lines[0].endswith(" de ani)")
    assert lines[1:] == ["sex:    feminin", "județ:  București, Sectorul 6"]


def test_cnp_resident_and_invalid(capsys):
    first12 = "970010170114"
    assert main(["cnp", first12 + str(cnp_check_digit(first12))]) == 0
    assert capsys.readouterr().out.splitlines() == ["născut: necunoscut (rezident/străin)", "sex:    necunoscut", "județ:  fără județ"]
    assert main(["cnp", "1800101221145"]) == 1
    assert capsys.readouterr().out.strip() == "invalid CNP"


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["date", "25.12.2026"], "vineri, 25 decembrie 2026 -- zi liberă (Crăciunul)"),
        (["date", "1", "decembrie", "2026", "--country", "MD"], "marți, 1 decembrie 2026 -- zi lucrătoare"),
        (["date", "5.12.2026"], "sâmbătă, 5 decembrie 2026 -- zi liberă"),
        (["date", "azi"], None),
    ],
)
def test_date(capsys, argv, out):
    assert main(argv) == 0
    printed = capsys.readouterr().out.strip()
    assert printed == out if out else " -- zi " in printed


@pytest.mark.parametrize("argv", [["date", "cândva"], ["date", "1.1.2000"]])
def test_date_invalid(argv):
    with pytest.raises(SystemExit):
        main(argv)


@pytest.mark.parametrize(("years", "text"), [(1, "1 an"), (19, "19 ani"), (20, "20 de ani"), (46, "46 de ani")])
def test_cnp_age_wording(capsys, years, text):
    born = dt.date.today().replace(month=1, day=1).replace(year=dt.date.today().year - years)
    assert main(["cnp", make_cnp(born, "M")]) == 0
    assert capsys.readouterr().out.splitlines()[0].endswith(f"({text})")


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["number", "1234"], "o mie două sute treizeci și patru"),
        (["number", "22", "--gender", "f"], "douăzeci și două"),
        (["number", "3,14"], "trei virgulă paisprezece"),
        (["number", "-5"], "minus cinci"),
        (["number", "o", "mie", "două", "sute"], "1200"),
        (["number", "douazeci si una de mii"], "21000"),
    ],
)
def test_number(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


@pytest.mark.parametrize("argv", [["number", "cinci banane"], ["number", "1,2,3"]])
def test_number_invalid(argv):
    with pytest.raises(SystemExit):
        main(argv)


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["roman", "1859"], "MDCCCLIX"),
        (["roman", "xix"], "19"),
        (["roman", "1859", "--century"], "secolul al XIX-lea"),
        (["roman", "2026", "--century"], "secolul al XXI-lea"),
    ],
)
def test_roman(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


@pytest.mark.parametrize("argv", [["roman", "IIII"], ["roman", "4000"], ["roman", "0", "--century"]])
def test_roman_invalid(argv):
    with pytest.raises(SystemExit):
        main(argv)


def test_county(capsys):
    assert main(["county", "Târgu", "Mureș"]) == 0
    assert capsys.readouterr().out.strip() == "județul Mureș (MS), reședință: Târgu Mureș"
    assert main(["county", "cs"]) == 0
    assert capsys.readouterr().out.strip() == "județul Caraș-Severin (CS), reședință: Reșița"
    assert main(["county", "Orhei"]) == 1
    assert capsys.readouterr().out.strip() == "unknown county"
    assert main(["county"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 42 and lines[0].split() == ["AB", "Alba", "Alba", "Iulia"]


@pytest.mark.parametrize(
    ("argv", "out"),
    [(["workdays", "12.2026"], "21"), (["workdays", "2026-12", "--country", "MD"], "22"), (["workdays", "8/2026", "--country", "md"], "19")],
)
def test_workdays_month(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


@pytest.mark.parametrize("argv", [["workdays", "decembrie"], ["workdays", "13.2026"], ["workdays", "1.12.2026"]])
def test_workdays_month_invalid(argv):
    with pytest.raises(SystemExit):
        main(argv)


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["phone", "069", "123", "456"], "+37369123456  +373 69 123 456  069 123 456  (MD, mobil)"),
        (["phone", "0040213151234"], "+40213151234  +40 21 315 1234  021 315 1234  (RO, fix)"),
        (["phone", "+40 722-123-456"], "+40722123456  +40 722 123 456  0722 123 456  (RO, mobil)"),
    ],
)
def test_phone(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


def test_phone_invalid(capsys):
    assert main(["phone", "12345"]) == 1
    assert capsys.readouterr().out.strip() == "not an MD or RO phone number"


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["plate", "cj12abc"], "CJ 12 ABC (RO, județul Cluj)"),
        (["plate", "B", "123", "XYZ"], "B 123 XYZ (RO, București)"),
        (["plate", "kba-123"], "KBA 123 (MD)"),
    ],
)
def test_plate(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


def test_plate_invalid(capsys):
    assert main(["plate", "12345"]) == 1
    assert capsys.readouterr().out.strip() == "not a valid plate"


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["postal", "400", "001"], "400001 (Cluj)"),
        (["postal", "030167"], "030167 (București, Sectorul 3)"),
        (["postal", "md2001"], "MD-2001 (Moldova)"),
        (["postal", "999999"], "999999"),
    ],
)
def test_postal(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


def test_postal_invalid(capsys):
    assert main(["postal", "12"]) == 1
    assert capsys.readouterr().out.strip() == "not a RO or MD postal code"


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["time", "14:30"], "14:30  ora paisprezece și treizeci de minute"),
        (["time", "zece", "fără", "un", "sfert"], "09:45  ora nouă și patruzeci și cinci de minute"),
        (["time", "9.05", "--digits"], "09:05  ora 9 și 5 minute"),
    ],
)
def test_time(capsys, argv, out):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


def test_time_invalid():
    with pytest.raises(SystemExit):
        main(["time", "25:00"])


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["holidays", "--next"], "vineri, 25 decembrie 2026  Crăciunul (peste 21 de zile)"),
        (["holidays"], "vineri, 25 decembrie 2026  Crăciunul (peste 21 de zile)"),
        (["holidays", "--next", "--country", "MD"], "vineri, 25 decembrie 2026  Nașterea lui Isus Hristos (Crăciunul pe stil nou) (peste 21 de zile)"),
    ],
)
def test_holidays_next(capsys, monkeypatch, argv, out):
    monkeypatch.setattr("routils.__main__._today", lambda: dt.date(2026, 12, 4))
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


def test_holidays_next_tomorrow(capsys, monkeypatch):
    monkeypatch.setattr("routils.__main__._today", lambda: dt.date(2026, 11, 29))
    assert main(["holidays", "--next"]) == 0
    assert capsys.readouterr().out.strip().endswith("(peste 1 zi)")


def test_holidays_next_real_today(capsys):
    assert main(["holidays", "--next"]) == 0
    assert "(peste " in capsys.readouterr().out


def test_stay(capsys):
    assert main(["stay", "28.11.2026", "3.12.2026"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "28 noiembrie – 3 decembrie 2026: 6 zile / 5 nopți",
        "  luni, 30 noiembrie 2026  Sfântul Andrei",
        "  marți, 1 decembrie 2026  Ziua Națională a României",
    ]
    assert main(["stay", "28.11.2026", "3.12.2026", "--country", "MD"]) == 0
    assert capsys.readouterr().out.splitlines() == ["28 noiembrie – 3 decembrie 2026: 6 zile / 5 nopți"]


@pytest.mark.parametrize("argv", [["stay", "3.12.2026", "1.12.2026"], ["stay", "ieri", "cândva"], ["stay", "1.1.2000", "2.1.2000"]])
def test_stay_invalid(argv):
    with pytest.raises(SystemExit):
        main(argv)


def test_split(capsys):
    assert main(["split", "1.000", "3", "--currency", "eur"]) == 0
    assert capsys.readouterr().out.splitlines() == ["1. 333,34 EUR", "2. 333,33 EUR", "3. 333,33 EUR"]
    assert main(["split", "100", "12", "--last-takes-rest"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == " 1. 8,33" and lines[-1] == "12. 8,37"


@pytest.mark.parametrize("argv", [["split", "abc", "3"], ["split", "100", "0"]])
def test_split_invalid(argv):
    with pytest.raises(SystemExit):
        main(argv)


@pytest.mark.parametrize(
    ("argv", "out"),
    [
        (["age", "10.12.2016", "--on", "4.12.2026"], "9 ani la 4 decembrie 2026"),
        (["age", "4.12.2016", "--on", "2026-12-04"], "10 ani la 4 decembrie 2026"),
        (["age", "1.1.1996", "--on", "1 ianuarie 2026"], "30 de ani la 1 ianuarie 2026"),
        (["age", "4.12.2025"], "1 an la 4 decembrie 2026"),
    ],
)
def test_age(capsys, monkeypatch, argv, out):
    monkeypatch.setattr("routils.__main__._today", lambda: dt.date(2026, 12, 4))
    assert main(argv) == 0
    assert capsys.readouterr().out.strip() == out


@pytest.mark.parametrize("argv", [["age", "ieri"], ["age", "1.1.2030", "--on", "1.1.2026"], ["age", "1.1.2000", "--on", "cândva"]])
def test_age_invalid(argv):
    with pytest.raises(SystemExit):
        main(argv)


@pytest.mark.parametrize(
    ("amount", "out"),
    [
        ("1.234,56", "o mie două sute treizeci și patru de lei și cincizeci și șase de bani"),
        ("1 500 lei", "o mie cinci sute de lei"),
        ("0,05", "cinci bani"),
        ("-3", "minus trei lei"),
    ],
)
def test_words_romanian_format(capsys, amount, out):
    assert main(["words", amount]) == 0
    assert capsys.readouterr().out.strip() == out
