"""Command line interface: ``python -m routils <command> ...``.

Commands:

* ``check VALUE`` -- say which identifiers ``VALUE`` is valid as (CNP, IDNP,
  IDNO, CUI, IBAN, phone, plate, postal code); exit status 1 if none. For a
  Romanian or Moldovan IBAN the bank is named when known.
* ``cnp VALUE`` -- decode a Romanian CNP: birth date, sex, age and county.
* ``words AMOUNT [--currency RON|MDL|EUR|USD|UAH|GBP|CHF]`` -- spell a money amount.
* ``split TOTAL PARTS [--last-takes-rest] [--currency CODE]`` -- installments that
  add up exactly to the total.
* ``translit TEXT`` -- Moldovan Cyrillic to Latin.
* ``holidays [YEAR] [--country RO|MD] [--next]`` -- list the public holidays of a year;
  ``--next`` shows the next holiday after today and how many days are left.
* ``workdays START END [--country RO|MD]`` -- count working days, both ends
  included; dates as ``1.12.2026``, ``2026-12-01`` or ``1 decembrie 2026``.
  ``workdays 12.2026`` (or ``2026-12``) counts a whole month.
* ``number VALUE [--gender m|f|n]`` -- digits to Romanian words (decimals too) or
  words back to digits: ``1234`` <-> ``o mie două sute treizeci și patru``.
* ``roman VALUE [--century]`` -- ``1859`` -> ``MDCCCLIX``, ``xix`` -> ``19``; with
  ``--century`` the century of a year (``secolul al XIX-lea``).
* ``ordinal N [--gender m|f|n] [--digits]`` -- ``al doilea``, ``a doua``.
* ``vat AMOUNT [--country RO|MD] [--reduced | --rate PERCENT] [--gross]`` --
  net, VAT and total for a net amount (or split a gross amount with ``--gross``).
* ``slug TEXT [--separator SEP] [--max-length N]`` -- ASCII slug.
* ``name TEXT [--initials]`` -- capitalize a person's name (or print its initials).
* ``phone VALUE`` -- normalize a Moldovan or Romanian phone number: E.164,
  international and national forms, mobile or landline.
* ``plate VALUE`` -- format a RO or MD vehicle plate and name the county of a RO one.
* ``postal VALUE`` -- normalize a RO or MD postal code; name the county (and the
  București sector) of a Romanian one.
* ``county [NAME]`` -- look up a Romanian county by name, plate code or seat; list
  all without NAME.
* ``district [NAME]`` -- look up a Moldovan district and its seat; list all without NAME.
* ``iban VALUE [--make COUNTRY]`` -- validate and format an IBAN, naming the bank
  when known; with ``--make`` build the IBAN from a country code and a BBAN.
* ``date TEXT [--country RO|MD]`` -- read a date (``mâine``, ``vinerea viitoare``,
  ``25.12.2026``) and show its weekday, holiday and working-day status.
* ``time TEXT [--digits]`` -- read a time (``14:30``, ``zece fără un sfert``) and say it
  in Romanian words.
* ``age BIRTH [--on DATE]`` -- age in full years, today or on a given day (a child's
  age on the day of departure).
* ``stay START END [--country RO|MD]`` -- describe a trip: period, ``5 zile / 4 nopți``
  and the public holidays that fall inside it.
* ``deadline START (--days N | --months N) [--procedural] [--country RO|MD]`` --
  last day of a legal term, moved past weekends and holidays.
* ``duration TEXT [--words]`` -- normalize a duration (``1h30m``, ``5400``, ``1:30``)
  to ``1 oră și 30 de minute`` and print the total seconds.
"""

import argparse
import datetime as _dt
import io
import re
import sys
from collections.abc import Callable, Sequence
from decimal import Decimal

from routils.cnp import cnp_age, cnp_birth_date, cnp_county, cnp_sex, is_valid_cnp
from routils.counties import COUNTIES, SEATS, find_county
from routils.cui import is_valid_cui
from routils.cyrillic import cyrillic_to_latin
from routils.dates import (
    WEEKDAYS,
    age,
    format_date,
    format_date_range,
    parse_date,
    parse_relative_date,
    parse_time,
    time_to_words,
)
from routils.deadlines import legal_deadline
from routils.districts import DISTRICTS, find_district
from routils.durations import format_duration, format_stay, parse_duration
from routils.holidays import COUNTRIES, holiday_name, holidays, holidays_between, next_holiday
from routils.iban import format_iban, iban_bank_name, is_valid_iban, make_iban
from routils.idno import is_valid_idno
from routils.idnp import is_valid_idnp
from routils.money import CURRENCIES, amount_to_words, format_amount, parse_amount, split_amount
from routils.names import capitalize_name, initials
from routils.numbers import GENDERS, decimal_to_words, words_to_number
from routils.ordinals import ordinal
from routils.phone import format_phone, is_mobile, normalize_phone, parse_phone
from routils.plates import format_plate, is_valid_plate, plate_country, plate_county
from routils.plural import count_noun
from routils.postal import bucharest_sector, is_valid_postal_code, normalize_postal_code, postal_county
from routils.roman import century, from_roman, to_roman
from routils.slugs import slugify
from routils.vat import split_gross, vat_amount, vat_rate
from routils.workdays import is_working_day, working_days_between, working_days_in_month

_MONTH_RE = re.compile(r"(?P<y1>\d{4})-(?P<m1>\d{1,2})|(?P<m2>\d{1,2})[./](?P<y2>\d{4})")

CHECKS: list[tuple[str, Callable[[str], bool]]] = [
    ("CNP", is_valid_cnp),
    ("IDNP", is_valid_idnp),
    ("IDNO", is_valid_idno),
    ("CUI", is_valid_cui),
    ("IBAN", is_valid_iban),
    ("phone", lambda v: normalize_phone(v) is not None),
    ("plate", is_valid_plate),
    ("postal code", is_valid_postal_code),
]


def _today() -> _dt.date:
    """Today's date; a function so tests can pin it."""
    return _dt.date.today()


def identify(value: str) -> list[str]:
    """Return the names of the identifier kinds ``value`` is valid as."""
    return [name for name, check in CHECKS if check(value)]


def _utf8_stdout() -> None:
    """Write UTF-8 when stdout uses a legacy code page (Windows pipes default to cp1252,
    which cannot encode ``ș``/``ț`` and would crash the command)."""
    stream = sys.stdout
    encoding = (getattr(stream, "encoding", None) or "").replace("-", "").lower()
    if encoding != "utf8" and isinstance(stream, io.TextIOWrapper):
        stream.reconfigure(encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    _utf8_stdout()
    parser = argparse.ArgumentParser(prog="routils", description="Utilities for Romanian and Moldovan data.")
    sub = parser.add_subparsers(dest="command", required=True)
    p_check = sub.add_parser("check", help="identify and validate a code or number")
    p_check.add_argument("value")
    p_cnp = sub.add_parser("cnp", help="decode a Romanian CNP")
    p_cnp.add_argument("value")
    p_words = sub.add_parser("words", help="spell a money amount in Romanian")
    p_words.add_argument("amount")
    p_words.add_argument("--currency", default="RON", choices=sorted(CURRENCIES))
    p_split = sub.add_parser("split", help="split an amount into equal installments")
    p_split.add_argument("total")
    p_split.add_argument("parts", type=int)
    p_split.add_argument("--last-takes-rest", action="store_true", help="put the extra bani on the last payment")
    p_split.add_argument("--currency", type=str.upper)
    p_tr = sub.add_parser("translit", help="Moldovan Cyrillic to Latin")
    p_tr.add_argument("text", nargs="+")
    p_hol = sub.add_parser("holidays", help="list the public holidays of a year")
    p_hol.add_argument("year", type=int, nargs="?")
    p_hol.add_argument("--next", action="store_true", help="the next holiday after today")
    p_hol.add_argument("--country", default="RO", type=str.upper, choices=COUNTRIES)
    p_work = sub.add_parser("workdays", help="count working days between two dates (both included)")
    p_work.add_argument("start")
    p_work.add_argument("end", nargs="?", help="omit it and give START as a month (12.2026 or 2026-12)")
    p_work.add_argument("--country", default="RO", type=str.upper, choices=COUNTRIES)
    p_num = sub.add_parser("number", help="number to Romanian words, or words to number")
    p_num.add_argument("value", nargs="+")
    p_num.add_argument("--gender", default="m", choices=GENDERS)
    p_rom = sub.add_parser("roman", help="Roman numerals both ways, or the century of a year")
    p_rom.add_argument("value")
    p_rom.add_argument("--century", action="store_true", help="print the century of the year VALUE")
    p_ord = sub.add_parser("ordinal", help="Romanian ordinal number")
    p_ord.add_argument("n", type=int)
    p_ord.add_argument("--gender", default="m", choices=GENDERS)
    p_ord.add_argument("--digits", action="store_true")
    p_vat = sub.add_parser("vat", help="net, VAT and total for an amount")
    p_vat.add_argument("amount")
    p_vat.add_argument("--country", default="RO", type=str.upper, choices=COUNTRIES)
    rate_group = p_vat.add_mutually_exclusive_group()
    rate_group.add_argument("--reduced", action="store_true", help="use the reduced rate of the country")
    rate_group.add_argument("--rate", help="VAT percent, overrides --country")
    p_vat.add_argument("--gross", action="store_true", help="AMOUNT already includes VAT")
    p_slug = sub.add_parser("slug", help="ASCII slug of a text")
    p_slug.add_argument("text", nargs="+")
    p_slug.add_argument("--separator", default="-")
    p_slug.add_argument("--max-length", type=int)
    p_name = sub.add_parser("name", help="capitalize a person's name")
    p_name.add_argument("text", nargs="+")
    p_name.add_argument("--initials", action="store_true", help="print the initials instead")
    p_phone = sub.add_parser("phone", help="normalize an MD or RO phone number")
    p_phone.add_argument("value", nargs="+")
    p_plate = sub.add_parser("plate", help="format a RO or MD vehicle plate")
    p_plate.add_argument("value", nargs="+")
    p_postal = sub.add_parser("postal", help="normalize a postal code and name its county")
    p_postal.add_argument("value", nargs="+")
    p_county = sub.add_parser("county", help="Romanian counties, plate codes and seats")
    p_county.add_argument("name", nargs="*")
    p_dist = sub.add_parser("district", help="Moldovan districts and their seats")
    p_dist.add_argument("name", nargs="*")
    p_iban = sub.add_parser("iban", help="validate and format an IBAN, or build one from a BBAN")
    p_iban.add_argument("value", nargs="+")
    p_iban.add_argument("--make", metavar="COUNTRY", help="treat VALUE as a BBAN and add the CCkk prefix")
    p_date = sub.add_parser("date", help="weekday, holiday and working-day status of a date")
    p_date.add_argument("text", nargs="+")
    p_date.add_argument("--country", default="RO", type=str.upper, choices=COUNTRIES)
    p_time = sub.add_parser("time", help="read a time and say it in Romanian")
    p_time.add_argument("text", nargs="+")
    p_time.add_argument("--digits", action="store_true", help="keep the numbers in digits")
    p_age = sub.add_parser("age", help="age in full years, today or on a given day")
    p_age.add_argument("birth")
    p_age.add_argument("--on", help="the day to compute the age on (default today)")
    p_stay = sub.add_parser("stay", help="describe a trip: period, days/nights and holidays inside it")
    p_stay.add_argument("start")
    p_stay.add_argument("end")
    p_stay.add_argument("--country", default="RO", type=str.upper, choices=COUNTRIES)
    p_dl = sub.add_parser("deadline", help="last day of a legal term")
    p_dl.add_argument("start")
    p_dl.add_argument("--days", type=int, default=0)
    p_dl.add_argument("--months", type=int, default=0)
    p_dl.add_argument("--procedural", action="store_true", help="free days: count neither the first nor the last day")
    p_dl.add_argument("--country", default="RO", type=str.upper, choices=COUNTRIES)
    p_dur = sub.add_parser("duration", help="normalize a duration and print it in seconds")
    p_dur.add_argument("text", nargs="+")
    p_dur.add_argument("--words", action="store_true", help="spell the counts in words")
    args = parser.parse_args(argv)

    if args.command == "check":
        kinds = identify(args.value)
        bank = iban_bank_name(args.value)
        kinds = [f"IBAN ({bank})" if kind == "IBAN" and bank else kind for kind in kinds]
        print(", ".join(kinds) if kinds else "not a valid identifier")
        return 0 if kinds else 1
    if args.command == "cnp":
        if not is_valid_cnp(args.value):
            print("invalid CNP")
            return 1
        born = cnp_birth_date(args.value.replace(" ", ""))
        age_text = count_noun(cnp_age(args.value) or 0, "an", "ani", digits=True)
        sex = {"M": "masculin", "F": "feminin"}.get(cnp_sex(args.value) or "", "necunoscut")
        facts = [
            ("născut", f"{format_date(born)} ({age_text})" if born else "necunoscut (rezident/străin)"),
            ("sex", sex),
            ("județ", cnp_county(args.value)),
        ]
        for key, info in facts:
            print(f"{key + ':':<8}{info}")
        return 0
    if args.command == "words":
        spelled = parse_amount(args.amount)  # same input rules as vat and split: 1.234,56 or 1 500 lei
        if spelled is None:
            parser.error(f"invalid amount: {args.amount!r}")
        print(amount_to_words(spelled, args.currency))
        return 0
    if args.command == "split":
        total = parse_amount(args.total)
        if total is None or args.parts < 1:
            parser.error("TOTAL must be an amount (1.234,56) and PARTS at least 1")
        payments = split_amount(total, args.parts, args.last_takes_rest)
        width = len(str(args.parts))
        for index, payment in enumerate(payments, 1):
            print(f"{index:>{width}}. {format_amount(payment, args.currency)}")
        return 0
    if args.command == "holidays" and (args.next or args.year is None):
        today = _today()
        upcoming, upcoming_name = next_holiday(today, args.country)
        left = count_noun((upcoming - today).days, "zi", "zile", "f", digits=True)
        print(f"{format_date(upcoming, weekday=True)}  {upcoming_name} (peste {left})")
        return 0
    if args.command == "holidays":
        try:
            days = holidays(args.year, args.country)
        except ValueError as error:
            parser.error(str(error))
        for day, name in days:
            print(f"{day.isoformat()}  {WEEKDAYS[day.weekday()]:<9} {name}")
        return 0
    if args.command == "workdays":
        if args.end is None:
            month = _MONTH_RE.fullmatch(args.start.strip())
            if month is None:
                parser.error("give two dates, or one month as 12.2026 or 2026-12")
            year, month_no = int(month["y1"] or month["y2"]), int(month["m1"] or month["m2"])
            try:
                print(working_days_in_month(year, month_no, args.country))
            except ValueError as error:
                parser.error(str(error))
            return 0
        start, end = parse_date(args.start), parse_date(args.end)
        if start is None or end is None:
            parser.error("dates must look like 1.12.2026, 2026-12-01 or 1 decembrie 2026")
        try:
            print(working_days_between(start, end, args.country))
        except ValueError as error:
            parser.error(str(error))
        return 0
    if args.command == "number":
        text = " ".join(args.value)
        if any(ch.isalpha() for ch in text):
            number = words_to_number(text)
            if number is None:
                parser.error(f"not a number in words: {text!r}")
            print(number)
            return 0
        try:
            print(decimal_to_words(text, args.gender))
        except ValueError as error:
            parser.error(str(error))
        return 0
    if args.command == "roman":
        if not args.value.isdigit():
            arabic = from_roman(args.value)
            if arabic is None:
                parser.error(f"not a Roman numeral: {args.value!r}")
            print(arabic)
            return 0
        try:
            print(century(int(args.value)) if args.century else to_roman(int(args.value)))
        except ValueError as error:
            parser.error(str(error))
        return 0
    if args.command == "ordinal":
        try:
            print(ordinal(args.n, args.gender, args.digits))
        except ValueError as error:
            parser.error(str(error))
        return 0
    if args.command == "vat":
        amount = parse_amount(args.amount)
        kind = "reduced" if args.reduced else "standard"
        rate = parse_amount(args.rate) if args.rate else vat_rate(args.country, kind)
        if amount is None or rate is None or rate < 0:
            parser.error("amount must be a number and rate a non-negative number, e.g. 1.234,56")
        if args.gross:
            net, vat = split_gross(amount, rate)
        else:
            net, vat = amount.quantize(Decimal("0.01")), vat_amount(amount, rate)
        rows = [("net", net), (f"TVA {rate.normalize():f}%".replace(".", ","), vat), ("total", net + vat)]
        for label, value in rows:
            print(f"{label + ':':<10}{format_amount(value):>14}")
        return 0
    if args.command == "slug":
        print(slugify(" ".join(args.text), args.separator, args.max_length))
        return 0
    if args.command == "name":
        text = " ".join(args.text)
        print(initials(text) if args.initials else capitalize_name(text))
        return 0
    if args.command == "phone":
        raw = " ".join(args.value)
        parsed = parse_phone(raw)
        if parsed is None:
            print("not an MD or RO phone number")
            return 1
        kind = "mobil" if is_mobile(raw) else "fix"
        print(f"{normalize_phone(raw)}  {format_phone(raw)}  {format_phone(raw, national=True)}  ({parsed[0]}, {kind})")
        return 0
    if args.command == "plate":
        plate = "".join(args.value)
        plate_from = plate_country(plate)
        if plate_from is None:
            print("not a valid plate")
            return 1
        county_of_plate = plate_county(plate)
        where = plate_from
        if county_of_plate:
            where += ", " + (county_of_plate if county_of_plate == "București" else f"județul {county_of_plate}")
        print(f"{format_plate(plate)} ({where})")
        return 0
    if args.command == "postal":
        postal = normalize_postal_code("".join(args.value))
        if postal is None:
            print("not a RO or MD postal code")
            return 1
        sector = bucharest_sector(postal)
        area = postal_county(postal) if postal[0].isdigit() else "Moldova"
        if sector:
            area = f"București, Sectorul {sector}"
        print(postal + (f" ({area})" if area else ""))
        return 0
    if args.command == "county":
        if not args.name:
            for _, plate, county in COUNTIES:
                print(f"{plate:<3} {county:<16} {SEATS[county]}")
            return 0
        found = find_county(" ".join(args.name))
        if found is None:
            print("unknown county")
            return 1
        print(f"județul {found[2]} ({found[1]}), reședință: {SEATS[found[2]]}")
        return 0
    if args.command == "district":
        if not args.name:
            for name, kind, seat in DISTRICTS:
                print(f"{name:<14} {kind:<10} {seat}")
            return 0
        entry = find_district(" ".join(args.name))
        if entry is None:
            print("unknown district")
            return 1
        print(f"{entry[1]} {entry[0]}, centru: {entry[2]}")
        return 0
    if args.command == "iban":
        iban = "".join(args.value)
        if args.make:
            try:
                iban = make_iban(args.make, iban)
            except ValueError as error:
                parser.error(str(error))
        if not is_valid_iban(iban):
            print("invalid IBAN")
            return 1
        bank = iban_bank_name(iban)
        print(format_iban(iban) + (f"  ({bank})" if bank else ""))
        return 0
    if args.command == "date":
        when = parse_relative_date(" ".join(args.text))
        if when is None:
            parser.error("dates must look like mâine, vineri, 1.12.2026 or 1 decembrie 2026")
        try:
            holiday = holiday_name(when, args.country)
            working = is_working_day(when, args.country)
        except ValueError as error:
            parser.error(str(error))
        status = "zi lucrătoare" if working else "zi liberă"
        print(f"{format_date(when, weekday=True)} -- {status}" + (f" ({holiday})" if holiday else ""))
        return 0
    if args.command == "time":
        moment = parse_time(" ".join(args.text))
        if moment is None:
            parser.error("times must look like 14:30, ora 9 or zece fără un sfert")
        print(f"{moment:%H:%M}  {time_to_words(moment, words=not args.digits)}")
        return 0
    if args.command == "age":
        birth = parse_date(args.birth)
        on = parse_relative_date(args.on) if args.on else _today()
        if birth is None or on is None:
            parser.error("dates must look like 1.12.2026, 2026-12-01 or 1 decembrie 2026")
        try:
            years = age(birth, on)
        except ValueError as error:
            parser.error(str(error))
        print(f"{count_noun(years, 'an', 'ani', digits=True)} la {format_date(on)}")
        return 0
    if args.command == "stay":
        first, last = parse_relative_date(args.start), parse_relative_date(args.end)
        if first is None or last is None:
            parser.error("dates must look like 1.12.2026, 2026-12-01, 1 decembrie 2026 or vineri")
        try:
            summary = f"{format_date_range(first, last)}: {format_stay(first, last)}"
            inside = holidays_between(first, last, args.country)
        except ValueError as error:
            parser.error(str(error))
        print(summary)
        for holiday_day, holiday_title in inside:
            print(f"  {format_date(holiday_day, weekday=True)}  {holiday_title}")
        return 0
    if args.command == "deadline":
        start = parse_date(args.start)
        if start is None:
            parser.error("dates must look like 1.12.2026, 2026-12-01 or 1 decembrie 2026")
        try:
            end = legal_deadline(
                start, days=args.days, months=args.months, procedural=args.procedural, country=args.country
            )
        except ValueError as error:
            parser.error(str(error))
        print(format_date(end, weekday=True))
        return 0
    if args.command == "duration":
        text = " ".join(args.text)
        seconds = int(text) if text.isdigit() else parse_duration(text)
        if seconds is None:
            parser.error(f"not a duration: {text!r} (try 2 ore și 5 minute, 1h30m or 1:30)")
        print(f"{format_duration(seconds, words=args.words)} ({seconds} s)")
        return 0
    print(cyrillic_to_latin(" ".join(args.text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
