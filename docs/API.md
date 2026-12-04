# routils API reference

Generated from the docstrings by `scripts/gen_docs.py`; do not edit by hand.

- [`routils.cnp`](#routilscnp)
- [`routils.counties`](#routilscounties)
- [`routils.cui`](#routilscui)
- [`routils.cyrillic`](#routilscyrillic)
- [`routils.dates`](#routilsdates)
- [`routils.deadlines`](#routilsdeadlines)
- [`routils.diacritics`](#routilsdiacritics)
- [`routils.districts`](#routilsdistricts)
- [`routils.durations`](#routilsdurations)
- [`routils.fraction`](#routilsfraction)
- [`routils.holidays`](#routilsholidays)
- [`routils.iban`](#routilsiban)
- [`routils.idno`](#routilsidno)
- [`routils.idnp`](#routilsidnp)
- [`routils.money`](#routilsmoney)
- [`routils.names`](#routilsnames)
- [`routils.numbers`](#routilsnumbers)
- [`routils.ordinals`](#routilsordinals)
- [`routils.phone`](#routilsphone)
- [`routils.plates`](#routilsplates)
- [`routils.plural`](#routilsplural)
- [`routils.postal`](#routilspostal)
- [`routils.roman`](#routilsroman)
- [`routils.slugs`](#routilsslugs)
- [`routils.vat`](#routilsvat)
- [`routils.workdays`](#routilsworkdays)

## routils.cnp

Validation of the Romanian personal numeric code (CNP).

Layout: S YY MM DD JJ NNN C
  S   sex and century (1/2: 1900s, 3/4: 1800s, 5/6: 2000s, 7/8: residents, 9: foreigners)
  YYMMDD  date of birth
  JJ  county code (01-52, or 70 for registrations without a county)
  NNN serial number
  C   check digit: sum of the first 12 digits times 279146358279, modulo 11 (10 becomes 1)

### `cnp_age(value: str, on: datetime.date | None = None) -> int | None`

Return the age in full years of the CNP holder on ``on`` (default today).

None for an invalid CNP, one whose century is not encoded, or a day before
the birth. Uses :func:`routils.dates.age`.

>>> import datetime
>>> cnp_age("1800101221144", on=datetime.date(2026, 12, 4))
46

### `cnp_birth_date(value: str) -> datetime.date | None`

Return the date of birth encoded in a CNP, or None if it cannot be determined.

For residents and foreigners (S = 7, 8, 9) the century is not encoded, so None is returned.

### `cnp_check_digit(first12: str) -> int`

Return the check digit for the first 12 digits of a CNP.

### `cnp_county(value: str) -> str | None`

Return the county name encoded in a valid CNP.

Returns ``"fără județ"`` for code 70 and None for an invalid CNP.

### `cnp_sex(value: str) -> str | None`

Return ``"M"`` or ``"F"`` for a valid CNP (odd first digit is male), None otherwise.

Foreigners (first digit 9) have no sex encoded, so None is returned.

>>> cnp_sex("1800101221144"), cnp_sex("2960229460013")
('M', 'F')

### `is_valid_cnp(value: str) -> bool`

Return True if ``value`` is a well-formed CNP with a plausible date, county and check digit.

### `make_cnp(born: datetime.date, sex: str, county: int = 40, serial: int = 1) -> str`

Build a valid CNP, for test fixtures and sample data.

``sex`` is ``"M"`` or ``"F"``; the first digit follows from it and the
century of ``born`` (1800-2099). ``county`` is a CNP county code (1-52 or 70).

>>> import datetime
>>> make_cnp(datetime.date(1980, 1, 1), "M", county=22, serial=114)
'1800101221144'

## routils.counties

Romanian counties (județe): names, vehicle registration codes and CNP county codes.

Each entry is ``(cnp_code, plate_code, name)``. București has CNP code 40 for
the city as a whole and 41-46 for sectors 1-6 (47 and 48 were used for the
former sectors 7 and 8).

### `county_by_cnp_code(code: int) -> str | None`

Return the county name for a CNP county code (1-52), or None if unknown.

### `county_by_plate_code(code: str) -> str | None`

Return the county name for a vehicle registration prefix such as ``"CJ"`` or ``"B"``.

### `county_seat(text: str) -> str | None`

Return the seat of a county given by name, plate code or seat.

>>> county_seat("Caras Severin")
'Reșița'

### `find_county(text: str) -> tuple[int, str, str] | None`

Find a county by name, plate code or seat, ignoring diacritics and case.

Returns the ``(cnp_code, plate_code, name)`` entry, or None.

>>> find_county("judetul Timis")
(35, 'TM', 'Timiș')
>>> find_county("cj")
(12, 'CJ', 'Cluj')
>>> find_county("Târgu Mureș")
(26, 'MS', 'Mureș')

## routils.cui

Validation of the Romanian company tax code (CUI / CIF).

A CUI has 2 to 10 digits; the last one is a check digit. The other digits are
left-padded with zeros to 9 positions, multiplied by the key ``753217532``,
summed, multiplied by 10 and taken modulo 11 (a result of 10 becomes 0).
VAT payers write it with an ``RO`` prefix (``RO14399840``).

### `cui_check_digit(body: str) -> int`

Return the check digit for a CUI without its last digit (1 to 9 digits).

### `is_valid_cui(value: str) -> bool`

Return True if ``value`` is a well-formed CUI/CIF with a correct check digit.

Spaces and an ``RO`` prefix are accepted.

### `make_cui(body: int | str) -> str`

Append the check digit to a CUI body (1 to 9 digits), for fixtures and sample data.

>>> make_cui(1439984)
'14399840'
>>> make_cui("1")
'19'

### `normalize_cui(value: str) -> str`

Strip spaces and an optional ``RO`` prefix: ``"RO 1439 9840"`` -> ``"14399840"``.

>>> normalize_cui("RO 1439 9840")
'14399840'

## routils.cyrillic

Transliteration of Moldovan Cyrillic (used until 1989) to the Latin alphabet.

``Кишинэу`` -> ``Chișinău``, ``Ӂурӂулешть`` -> ``Giurgiulești``, ``Штефан чел Маре`` ->
``Ștefan cel Mare``.

The rules mirror Romanian spelling:

* ``к``/``г`` become ``ch``/``gh`` before a front vowel (``е``, ``и``, ``ь``,
  ``я``, ``ю``) and ``c``/``g`` otherwise;
* ``ч``/``ӂ`` become ``c``/``g`` before a front vowel and ``ci``/``gi`` otherwise;
* ``я`` is ``ia`` at the start of a word, after a vowel and after ``к``/``г``
  (``кяр`` -> ``chiar``), and ``ea`` after other consonants (``мя`` -> ``mea``);
* ``ы`` is ``î`` at the start or end of a word and ``â`` inside it;
* ``ь`` is a final short ``i`` (``лупь`` -> ``lupi``).

Text that is not Cyrillic is copied unchanged.

### `cyrillic_to_latin(text: str) -> str`

Transliterate Moldovan Cyrillic text to the Romanian Latin alphabet.

>>> cyrillic_to_latin("Република Молдова, Кишинэу")
'Republica Moldova, Chișinău'
>>> cyrillic_to_latin("Штефан чел Маре")
'Ștefan cel Mare'

## routils.dates

Dates and times written in Romanian: ``5 martie 2026``, ``joi, 5 martie 2026``, ``ora două fix``.

Parsing accepts full or abbreviated month names (``ian``, ``feb.``, ``mart.``,
``sept``) -- any prefix of at least three letters -- with or without diacritics
and in any letter case, as well as numeric dates in the usual ``DD.MM.YYYY``
form and ISO ``YYYY-MM-DD``.

### `add_months(value: datetime.date, months: int) -> datetime.date`

Move ``months`` calendar months, clamping to the end of a shorter month.

>>> import datetime
>>> add_months(datetime.date(2026, 1, 31), 1)
datetime.date(2026, 2, 28)
>>> add_months(datetime.date(2026, 12, 4), -12)
datetime.date(2025, 12, 4)

### `age(born: datetime.date, on: datetime.date | None = None) -> int`

Return the age in full years on ``on`` (default today), e.g. a child's age on the day of departure.

Someone born on 29 February turns a year older on 1 March in non-leap years.

>>> import datetime as dt
>>> age(dt.date(2016, 12, 10), on=dt.date(2026, 12, 4))
9
>>> age(dt.date(2016, 12, 4), on=dt.date(2026, 12, 4))
10

### `format_date(value: datetime.date, weekday: bool = False, first_as_word: bool = False) -> str`

Format a date as ``5 martie 2026`` (``joi, 5 martie 2026`` with ``weekday=True``).

With ``first_as_word=True`` the first day of a month is written the way it
is read, ``întâi decembrie 2026`` (as on invitations and in official texts).

>>> import datetime
>>> format_date(datetime.date(2026, 3, 5), weekday=True)
'joi, 5 martie 2026'
>>> format_date(datetime.date(2026, 12, 1), first_as_word=True)
'întâi decembrie 2026'

### `format_date_range(start: datetime.date, end: datetime.date, separator: str = '–') -> str`

Format a period the short Romanian way, writing shared parts only once.

The separator is an en dash; it is spaced when the two ends have more than
one word each.

>>> import datetime as dt
>>> format_date_range(dt.date(2026, 12, 1), dt.date(2026, 12, 5))
'1–5 decembrie 2026'
>>> format_date_range(dt.date(2026, 11, 28), dt.date(2026, 12, 3))
'28 noiembrie – 3 decembrie 2026'
>>> format_date_range(dt.date(2026, 12, 30), dt.date(2027, 1, 2))
'30 decembrie 2026 – 2 ianuarie 2027'

### `month_name(month: int) -> str`

Return the Romanian name of ``month`` (1-12), lowercase.

### `parse_date(value: str) -> datetime.date | None`

Parse a Romanian date such as ``5 martie 2026`` or ``05.03.2026``; return None if invalid.

>>> parse_date("5 mart. 2026")
datetime.date(2026, 3, 5)
>>> parse_date("2026-03-05")
datetime.date(2026, 3, 5)
>>> parse_date("întâi decembrie 2026")
datetime.date(2026, 12, 1)

### `parse_relative_date(value: str, today: datetime.date | None = None) -> datetime.date | None`

Parse a date said relative to today, falling back to :func:`parse_date`.

Understands ``azi``/``astăzi``, ``mâine``, ``poimâine``, ``ieri``,
``alaltăieri``, ``peste 3 zile`` / ``în 2 săptămâni`` / ``peste o lună``,
``acum 5 zile`` and weekday names (``vineri``, ``vinerea viitoare``: the
next such day after today). ``today`` defaults to :meth:`datetime.date.today`.

>>> import datetime as dt
>>> day = dt.date(2026, 12, 4)   # a Friday
>>> parse_relative_date("poimâine", day)
datetime.date(2026, 12, 6)
>>> parse_relative_date("peste 2 săptămâni", day)
datetime.date(2026, 12, 18)
>>> parse_relative_date("luni", day)
datetime.date(2026, 12, 7)
>>> parse_relative_date("1 ianuarie 2027", day)
datetime.date(2027, 1, 1)

### `parse_time(value: str) -> datetime.time | None`

Read a time of day: ``14:30``, ``ora 9``, ``nouă și jumătate``, ``zece fără un sfert``.

Accepts what :func:`time_to_words` writes, digits with ``:`` or ``.``, and
the spoken forms with ``și`` / ``fără``, ``jumătate`` and ``un sfert``.
Hours are read as given (24-hour clock); None if the text is not a time.

>>> parse_time("ora paisprezece și treizeci de minute")
datetime.time(14, 30)
>>> parse_time("zece fără un sfert")
datetime.time(9, 45)
>>> parse_time("La ora 9.05")
datetime.time(9, 5)

### `time_to_words(value: datetime.time, words: bool = True) -> str`

Say a time of day the way it is announced in Romanian (24-hour clock).

The hour agrees with the feminine ``ora`` (``ora două``), except ``ora unu`` and
``ora douăzeci și unu``;
a full hour is ``fix``.

>>> time_to_words(_dt.time(14, 30))
'ora paisprezece și treizeci de minute'
>>> time_to_words(_dt.time(1, 0))
'ora unu fix'
>>> time_to_words(_dt.time(9, 5), words=False)
'ora 9 și 5 minute'

## routils.deadlines

Legal deadlines (``termene``) counted the way Romanian and Moldovan law counts them.

* A term in days does not count the day it starts from; it ends on the last day
  (Codul civil RO art. 2553; the Moldovan Civil Code counts the same way).
* Romanian civil procedure counts *free days* (``zile libere``, Codul de
  procedură civilă art. 181): neither the first nor the last day is counted,
  so the act can be done on the day after. Use ``procedural=True``.
* A term in months ends on the same day of the last month, or on the last day
  of that month when it has no such day (31 January + 1 month = 28 February).
* When the last day is not a working day, the term moves to the next working
  day (see :mod:`routils.workdays`).

### `legal_deadline(start: datetime.date, *, days: int = 0, months: int = 0, procedural: bool = False, country: str = 'RO') -> datetime.date`

Return the last day on which an act can still be done.

``start`` is the day the term starts to run (communication, signature...).
Give ``days`` or ``months`` (or both: months are added first).

>>> import datetime
>>> legal_deadline(datetime.date(2026, 12, 4), days=15)   # ends on Saturday
datetime.date(2026, 12, 21)
>>> legal_deadline(datetime.date(2026, 12, 4), days=10, procedural=True)
datetime.date(2026, 12, 15)
>>> legal_deadline(datetime.date(2026, 10, 30), months=1)  # 30 Nov is Sf. Andrei
datetime.date(2026, 12, 2)

## routils.diacritics

Helpers for Romanian diacritics.

* ``fix_mojibake`` repairs text that was UTF-8 but got decoded as Latin-1/CP1252
  (``"BucureÈ™ti"`` -> ``"București"``).
* ``normalize_diacritics`` replaces the legacy cedilla letters ş ţ Ş Ţ with the
  correct comma-below letters ș ț Ș Ț.
* ``strip_diacritics`` removes all diacritics (``"Țară"`` -> ``"Tara"``), useful
  for slugs, file names and systems that only accept ASCII.

### `fix_mojibake(text: str, max_rounds: int = 3) -> str`

Undo UTF-8 text that was wrongly decoded as CP1252 or Latin-1.

Repeats up to ``max_rounds`` times for double-encoded text. Text that does
not look like mojibake is returned unchanged.

### `normalize_diacritics(text: str) -> str`

Replace cedilla ş/ţ (and capitals) with comma-below ș/ț.

### `strip_diacritics(text: str) -> str`

Remove diacritics, keeping the base letters.

## routils.districts

Administrative units of the Republic of Moldova: 32 districts (raioane),
the municipalities with district status and the autonomous territorial unit
of Găgăuzia.

Each entry is ``(name, kind, seat)`` where ``kind`` is ``"raion"``,
``"municipiu"`` or ``"UTA"``. Names use the official Moldovan spelling with
``î`` inside words (``Hîncești``, ``Rîșcani``); lookups also accept ``â``,
missing diacritics, any case and a leading ``raionul``/``municipiul``.

### `district_seat(name: str) -> str | None`

Return the seat (centrul raional) of a district, e.g. ``Cocieri`` for Dubăsari.

>>> district_seat("Dubasari")
'Cocieri'

### `find_district(name: str) -> tuple[str, str, str] | None`

Return the ``(name, kind, seat)`` entry for a district name, or None.

>>> find_district("raionul hancesti")
('Hîncești', 'raion', 'Hîncești')
>>> find_district("Gagauzia")
('Găgăuzia', 'UTA', 'Comrat')

## routils.durations

Durations written in Romanian: ``2 ore și 5 minute``, ``o zi, 3 ore și 20 de minute``.

Useful for travel times, trip lengths and countdowns. Units are days, hours,
minutes and seconds; zero parts are left out.

### `format_duration(value: int | datetime.timedelta, words: bool = False, max_units: int | None = None, short: bool = False) -> str`

Spell a duration given in seconds or as a :class:`~datetime.timedelta`.

Counts are written in digits by default, in words with ``words=True``.
``max_units`` keeps only the largest non-zero units, rounding the rest down.
``short=True`` gives the compact form used in timetables: ``2 h 5 min``.

>>> format_duration(7500)
'2 ore și 5 minute'
>>> format_duration(_dt.timedelta(days=1, hours=3, minutes=20), words=True)
'o zi, trei ore și douăzeci de minute'
>>> format_duration(90061, max_units=2)
'1 zi și 1 oră'
>>> format_duration(7500, short=True)
'2 h 5 min'

### `format_stay(start: datetime.date, end: datetime.date, words: bool = False) -> str`

Describe a trip from ``start`` to ``end`` the way tour offers do: ``5 zile / 4 nopți``.

Both the departure and the return day count as days; a same-day trip is
just ``1 zi``.

>>> import datetime as dt
>>> format_stay(dt.date(2026, 12, 1), dt.date(2026, 12, 5))
'5 zile / 4 nopți'
>>> format_stay(dt.date(2026, 12, 1), dt.date(2026, 12, 2), words=True)
'două zile / o noapte'

### `parse_duration(text: str) -> int | None`

Read a duration back into seconds; None if the text is not a duration.

Accepts what :func:`format_duration` writes (``2 ore și 5 minute``,
``o zi``), short forms (``1h30m``, ``90 min``, ``2 h 15 min``) and clock
style ``H:MM`` or ``H:MM:SS``. Diacritics are optional.

>>> parse_duration("2 ore și 5 minute")
7500
>>> parse_duration("1h30m")
5400
>>> parse_duration("o zi, 3 ore")
97200
>>> parse_duration("1:05:30")
3930

## routils.fraction

Fractions in Romanian words: ``o doime``, ``trei pătrimi``, ``doi întregi și o zecime``.

Denominators 2 to 10, 100 and 1000 have their own nouns (``doime``,
``treime``, ..., ``zecime``, ``sutime``, ``miime``); they are feminine, so the
numerator agrees: ``o treime``, ``două treimi``, ``douăzeci de sutimi``. With
``common=True`` the everyday words are used for halves and quarters:
``o jumătate``, ``un sfert``, ``trei sferturi``.

### `fraction_to_words(numerator: int | fractions.Fraction, denominator: int | None = None, common: bool = False) -> str`

Spell ``numerator / denominator`` (or a :class:`~fractions.Fraction`) in Romanian.

The fraction is not reduced: ``2/4`` is ``două pătrimi``. A numerator at
least as large as the denominator gives whole units first.

>>> fraction_to_words(3, 4)
'trei pătrimi'
>>> fraction_to_words(3, 4, common=True)
'trei sferturi'
>>> fraction_to_words(Fraction(1, 2), common=True)
'o jumătate'
>>> fraction_to_words(21, 10)
'doi întregi și o zecime'

## routils.holidays

Public holidays in Romania and Moldova, including Orthodox Easter.

Romania: Codul muncii, art. 139, with the days added since 2017 (24 ianuarie
and 1 iunie from 2017, Vinerea Mare from 2018, 6 and 7 ianuarie from 2024).
Moldova: Codul muncii, art. 111.

Both countries follow the Orthodox (Julian) Easter. Holidays that fall on a
weekend are not moved. Years before 2017 are not supported, because the lists
changed several times before then.

### `holiday_name(value: datetime.date, country: str = 'RO') -> str | None`

Return the name of the holiday on ``value``, or ``None`` on an ordinary day.

>>> import datetime
>>> holiday_name(datetime.date(2026, 12, 1))
'Ziua Națională a României'
>>> holiday_name(datetime.date(2026, 8, 31), "MD")
'Limba noastră'

### `holidays(year: int, country: str = 'RO') -> list[tuple[datetime.date, str]]`

Return the public holidays of ``year`` as sorted ``(date, name)`` pairs.

>>> [d.isoformat() for d, _ in holidays(2026, "MD")][:4]
['2026-01-01', '2026-01-07', '2026-01-08', '2026-03-08']
>>> len(holidays(2026, "RO"))
17

### `holidays_between(start: datetime.date, end: datetime.date, country: str = 'RO') -> list[tuple[datetime.date, str]]`

Return the holidays from ``start`` to ``end``, both included, in date order.

Handy for showing which days off fall inside a trip or a leave request.

>>> import datetime as dt
>>> holidays_between(dt.date(2026, 12, 20), dt.date(2027, 1, 3))  # doctest: +NORMALIZE_WHITESPACE
[(datetime.date(2026, 12, 25), 'Crăciunul'), (datetime.date(2026, 12, 26), 'Crăciunul'),
 (datetime.date(2027, 1, 1), 'Anul Nou'), (datetime.date(2027, 1, 2), 'Anul Nou')]

### `is_holiday(value: datetime.date, country: str = 'RO') -> bool`

Return ``True`` when ``value`` is a public holiday in ``country``.

>>> import datetime
>>> is_holiday(datetime.date(2026, 4, 10))  # Vinerea Mare
True
>>> is_holiday(datetime.date(2026, 4, 10), "MD")
False

### `next_holiday(after: datetime.date, country: str = 'RO') -> tuple[datetime.date, str]`

Return the first holiday strictly after ``after``.

>>> import datetime as dt
>>> next_holiday(dt.date(2026, 12, 4))
(datetime.date(2026, 12, 25), 'Crăciunul')
>>> next_holiday(dt.date(2026, 12, 4), "MD")
(datetime.date(2026, 12, 25), 'Nașterea lui Isus Hristos (Crăciunul pe stil nou)')

### `orthodox_easter(year: int) -> datetime.date`

Return the date of Orthodox Easter in ``year`` (Gregorian calendar).

Meeus' Julian algorithm, shifted by the Julian--Gregorian difference.

>>> orthodox_easter(2026)
datetime.date(2026, 4, 12)
>>> orthodox_easter(2027)
datetime.date(2027, 5, 2)

## routils.iban

IBAN validation with extra checks for Moldovan and Romanian accounts.

The generic check (ISO 13616): move the first four characters to the end,
replace letters with numbers (A=10 ... Z=35) and the result modulo 97 must be 1.

### `compact_iban(value: str) -> str`

Remove spaces and dashes and uppercase the IBAN.

### `format_iban(value: str) -> str`

Return the IBAN in groups of four characters, e.g. ``MD24 AG00 ...``.

>>> format_iban("md24ag000225100013104168")
'MD24 AG00 0225 1000 1310 4168'

### `iban_bank_code(value: str) -> str`

Return the bank code for MD and RO IBANs (characters 5-8, e.g. ``AG00``, ``BTRL``).

### `iban_bank_name(value: str) -> str | None`

Return the bank name for a valid IBAN whose bank code is known, else None.

>>> iban_bank_name("RO66 BACX 0000 0012 3456 7890")
'UniCredit Bank'
>>> iban_bank_name("MD24AG000225100013104168")
'Moldova Agroindbank (maib)'

### `iban_check_digits(country: str, bban: str) -> str`

Return the two ISO 13616 check digits for ``country`` + ``bban``.

>>> iban_check_digits("MD", "AG000225100013104168")
'24'

### `is_valid_iban(value: str) -> bool`

Return True if ``value`` is a valid IBAN.

Countries listed in ``IBAN_LENGTHS`` must also have the right length;
other countries only get the shape and mod-97 checks.

### `make_iban(country: str, bban: str) -> str`

Build a full IBAN from a country code and a BBAN (bank code + account).

Handy for test fixtures and for completing account numbers that were
stored without the ``CCkk`` prefix. The length is checked for countries in
:data:`IBAN_LENGTHS`.

>>> make_iban("ro", "BTRL 0130 1205 A126 95XX")
'RO91BTRL01301205A12695XX'

## routils.idno

Validation of the Moldovan state identification number of legal entities (IDNO).

An IDNO has 13 digits and starts with ``1`` (IDNPs of natural persons start
with ``0`` or ``2``). Its last digit is checked with the same 7-3-1 weights as
the IDNP, see :mod:`routils.idnp`.

### `is_valid_idno(value: str) -> bool`

Return True if ``value`` is a well-formed IDNO with a correct check digit.

Spaces are ignored.

### `make_idno(year: int = 2003, office: int = 0, serial: int = 1) -> str`

Build a valid IDNO (company code), for test fixtures and sample data.

Same layout as :func:`routils.idnp.make_idnp`, starting with ``1``.

>>> make_idno(2003, 600, 12345)
'1003600123459'

### `md_code_kind(value: str) -> str | None`

Classify a Moldovan 13-digit code: ``"IDNO"`` (company), ``"IDNP"`` (person) or ``None``.

## routils.idnp

Validation of the Moldovan personal identification number (IDNP).

An IDNP has 13 digits. The last digit is a check digit: the first 12 digits
are multiplied by the repeating weights 7, 3, 1, summed, and the check digit
is that sum modulo 10.

### `idnp_check_digit(first12: str) -> int`

Return the check digit for the first 12 digits of an IDNP.

### `is_valid_idnp(value: str) -> bool`

Return True if ``value`` is a well-formed IDNP with a correct check digit.

Spaces are ignored, so ``"2002 0000 0000 9"`` is accepted.

### `make_idnp(year: int = 2002, office: int = 0, serial: int = 1) -> str`

Build a valid IDNP, for test fixtures and sample data.

The layout follows real numbers: ``2``, the last three digits of the year
the number was assigned, a three-digit office code, a five-digit serial
and the check digit.

>>> make_idnp(2002, 0, 9)
'2002000000097'

### `make_md_code(kind: str, year: int, office: int, serial: int) -> str`

Build a 13-digit Moldovan code: ``kind`` digit, year, office, serial, check digit.

``kind`` is ``"2"`` for an IDNP and ``"1"`` for an IDNO; see :func:`make_idnp`.

## routils.money

Amounts of money in Romanian words (``o sută douăzeci de lei și cincizeci de bani``).

Supported currencies: ``RON`` and ``MDL`` (lei / bani), ``EUR`` (euro / eurocenți),
``USD`` (dolari / cenți), ``UAH`` (grivne / copeici), ``GBP`` (lire sterline /
pence) and ``CHF`` (franci elvețieni / centimi).

### `amount_in_full(amount: int | str | decimal.Decimal, currency: str = 'RON', capitalize: bool = False) -> str`

Write an amount in figures followed by words, as required in contracts and receipts.

With ``capitalize=True`` the words start with a capital letter, the usual
style on invoices (``Suma: O mie de lei``).

>>> amount_in_full("1234.5", "MDL")
'1.234,50 MDL (o mie două sute treizeci și patru de lei și cincizeci de bani)'
>>> amount_in_full(100, capitalize=True)
'100,00 RON (O sută de lei)'

### `amount_to_words(amount: int | float | str | decimal.Decimal, currency: str = 'RON', show_zero_cents: bool = False) -> str`

Spell a money amount in Romanian.

``amount`` may be an int, a :class:`~decimal.Decimal` or a numeric string;
it is rounded to two decimals. Floats are accepted but converted through
``str`` to avoid binary rounding surprises.

>>> amount_to_words("123.50")
'o sută douăzeci și trei de lei și cincizeci de bani'
>>> amount_to_words(1, "EUR")
'un euro'

### `format_amount(amount: int | str | decimal.Decimal, currency: str | None = None, decimals: int = 2) -> str`

Format an amount the Romanian way: ``.`` between thousands, ``,`` before decimals.

>>> format_amount("1234567.5")
'1.234.567,50'
>>> format_amount(-1500, "MDL", decimals=0)
'-1.500 MDL'

### `parse_amount(text: str) -> decimal.Decimal | None`

Parse ``1.234,56``, ``1 234,56 lei`` or ``1234.56`` into a Decimal; None if not a number.

A single ``.`` or ``,`` followed by exactly three digits is read as a
thousands separator (``1.500`` is one thousand five hundred).

>>> parse_amount("1.234,56 lei")
Decimal('1234.56')

### `split_amount(total: int | str | decimal.Decimal, parts: int, last_takes_rest: bool = False) -> list[decimal.Decimal]`

Split ``total`` into ``parts`` payments that differ by at most one ban and add up exactly.

Useful for installments (rate) and for sharing a bill. The extra bani go
to the first payments, or all to the last one with ``last_takes_rest=True``.

>>> split_amount("100", 3)
[Decimal('33.34'), Decimal('33.33'), Decimal('33.33')]
>>> split_amount("100", 3, last_takes_rest=True)
[Decimal('33.33'), Decimal('33.33'), Decimal('33.34')]

## routils.names

Person names: ``ION POPESCU-IONESCU`` -> ``Ion Popescu-Ionescu``.

Names exported from registries and forms often arrive in capitals, in
lowercase or with old cedilla diacritics. :func:`capitalize_name` fixes the
letter case of every part (also after ``-`` and ``'``), keeps particles such as
``de`` or ``van`` lowercase inside a name and normalizes ``ş``/``ţ`` to ``ș``/``ț``.

### `capitalize_name(value: str) -> str`

Return ``value`` with each part of the name capitalized.

Extra whitespace is collapsed; particles stay lowercase unless they start the name.

>>> capitalize_name("ION POPESCU-IONESCU")
'Ion Popescu-Ionescu'
>>> capitalize_name("  ŞTEFAN   ŢURCANU ")
'Ștefan Țurcanu'
>>> capitalize_name("MARIA DE LA VRANCEA")
'Maria de la Vrancea'
>>> capitalize_name("o'brien")
"O'Brien"

### `initials(value: str) -> str`

Return the initials of a name, one per word and per hyphenated part.

Particles are skipped.

>>> initials("ion popescu-ionescu")
'I.P.I.'
>>> initials("Maria de la Vrancea")
'M.V.'

### `official_name(first: str, last: str) -> str`

Write a name the way Romanian and Moldovan registries do: surname in capitals first.

>>> official_name("ion", "popescu-ionescu")
'POPESCU-IONESCU Ion'
>>> official_name("Ana Maria", "ţurcanu")
'ȚURCANU Ana Maria'

### `split_official_name(value: str) -> tuple[str, str] | None`

Split ``POPESCU Ion`` (surname in capitals) into ``(first, last)``, nicely capitalized.

The surname is the run of all-capital words; it may come first or last.
Returns None when the capitals do not mark a surname (all words capitalized
the same way, or capitals in the middle).

>>> split_official_name("POPESCU-IONESCU Ion")
('Ion', 'Popescu-Ionescu')
>>> split_official_name("Ana Maria ȚURCANU")
('Ana Maria', 'Țurcanu')

## routils.numbers

Romanian numbers in words, as written on invoices, contracts and cheques.

Romanian number words agree in gender with the noun they count:

* masculine: ``doi lei``, ``douăzeci și unu de lei``
* feminine: ``două mii``, ``douăzeci și una de mii``
* neuter: ``două milioane``, ``douăzeci și unu de milioane``

Counts whose last two digits are 00 or 20..99 take the preposition ``de``
before the noun (``douăzeci de lei``, ``o sută de lei``); 1..19 do not
(``nouăsprezece lei``, ``o sută cinci lei``). :func:`needs_de` exposes that rule.

### `decimal_to_words(value: int | str | decimal.Decimal, gender: str = 'm') -> str`

Spell a decimal number the way it is read aloud: ``trei virgulă paisprezece``.

The digits after the comma are read as one number, with each leading zero
said as ``zero`` (``0,05`` is ``zero virgulă zero cinci``); trailing zeros
are kept as written. In strings a lone ``,`` or ``.`` is the decimal mark
(``3,141`` and ``3.141`` are both pi-ish); with both present the last one is
(``1.234,5``).

>>> decimal_to_words("3,14")
'trei virgulă paisprezece'
>>> decimal_to_words("0.05")
'zero virgulă zero cinci'
>>> decimal_to_words("2,5", gender="f")
'două virgulă cinci'

### `needs_de(n: int) -> bool`

Return True if a count of ``n`` takes ``de`` before the noun (``20 de lei``).

### `number_to_words(n: int, gender: str = 'm') -> str`

Spell the integer ``n`` in Romanian.

``gender`` is the gender of the counted noun: ``"m"`` (default), ``"f"`` or ``"n"``.

>>> number_to_words(1234)
'o mie două sute treizeci și patru'
>>> number_to_words(22, gender="f")
'douăzeci și două'

### `percent_to_words(value: int | str | decimal.Decimal) -> str`

Spell a percentage: ``douăzeci la sută``, ``doi virgulă cinci la sută``.

A trailing ``%`` in a string is ignored.

>>> percent_to_words("19%")
'nouăsprezece la sută'
>>> percent_to_words("2,5")
'doi virgulă cinci la sută'

### `words_to_number(text: str) -> int | None`

Read a number written in Romanian words; None if the text is not one.

The inverse of :func:`number_to_words`, forgiving about diacritics, letter
case and the feminine forms (``douăzeci și două de mii``).

>>> words_to_number("o mie două sute treizeci și patru")
1234
>>> words_to_number("Doua sute de mii")
200000
>>> words_to_number("minus cinci")
-5

## routils.ordinals

Ordinal numbers in Romanian: ``primul``, ``al doilea``, ``a doua``, ``al 21-lea``.

The ordinal is built from the cardinal (:func:`routils.numbers.number_to_words`)
by changing its last word: the masculine/neuter form is ``al`` + cardinal +
``-lea`` (``al optulea``, ``al o sutălea``), the feminine form is ``a`` +
cardinal + ``-a`` (``a opta``, ``a o suta``). One is ``primul`` / ``prima``,
except at the end of a compound number (``al douăzeci și unulea``,
``a douăzeci și una``).

### `ordinal(n: int, gender: str = 'm', digits: bool = False) -> str`

Return the Romanian ordinal of ``n`` (1 to 999 999).

``gender`` is ``"m"``, ``"f"`` or ``"n"`` (neuter uses the masculine form).
With ``digits=True`` the number stays in digits: ``al 2-lea``, ``a 2-a``.

>>> ordinal(1), ordinal(1, "f")
('primul', 'prima')
>>> ordinal(2), ordinal(2, "f")
('al doilea', 'a doua')
>>> ordinal(21), ordinal(21, "f")
('al douăzeci și unulea', 'a douăzeci și una')
>>> ordinal(100, "f"), ordinal(1000)
('a o suta', 'al o miilea')
>>> ordinal(12, "f", digits=True)
'a 12-a'

## routils.phone

Moldovan and Romanian phone numbers: normalization to E.164, formatting, mobile check.

Accepted inputs (spaces, dots, dashes and parentheses are ignored):

* international: ``+373 69 123 456``, ``0040 722 123 456``
* national: ``069 123 456`` (Moldova, 0 + 8 digits), ``0722 123 456`` (Romania, 0 + 9 digits)

### `format_phone(value: str, national: bool = False) -> str | None`

Return a readable international form: ``+373 69 123 456`` / ``+40 722 123 456``.

With ``national=True`` the number is written as dialled inside the country,
with the trunk ``0``: ``069 123 456`` / ``0722 123 456``. Bucharest numbers
keep their two-digit area code apart: ``021 315 1234``.

>>> format_phone("+40721234567")
'+40 721 234 567'
>>> format_phone("+37369123456", national=True)
'069 123 456'

### `is_mobile(value: str) -> bool`

Return True for Moldovan (6x, 7x) and Romanian (7x) mobile numbers.

### `normalize_phone(value: str) -> str | None`

Return the number in E.164 form (``+37369123456``) or ``None`` if it is not valid.

>>> normalize_phone("069 123 456")
'+37369123456'

### `parse_phone(value: str) -> tuple[str, str] | None`

Return ``(country, national_number)`` or ``None`` if ``value`` is not an MD/RO number.

## routils.plates

Vehicle registration plates of Romania and Moldova (standard private plates).

* Romania: county prefix + 2 digits + 3 letters (``CJ 12 ABC``). București uses
  ``B`` with 2 or 3 digits (``B 123 ABC``). The letter group contains no ``Q``
  and does not start with ``I`` or ``O``.
* Moldova: 3 letters + 3 digits (``ABC 123``).

Temporary, diplomatic, military and government plates are not covered.

### `format_plate(value: str) -> str`

Return the plate in its usual spaced form (``CJ 12 ABC``, ``ABC 123``); raise ValueError if invalid.

>>> format_plate("b123abc")
'B 123 ABC'
>>> format_plate("kba123")
'KBA 123'

### `is_valid_plate(value: str, country: str | None = None) -> bool`

Return True for a standard RO or MD plate; restrict with ``country="RO"`` or ``"MD"``.

### `plate_country(value: str) -> str | None`

Return ``"RO"``, ``"MD"`` or None.

### `plate_county(value: str) -> str | None`

Return the Romanian county of a RO plate (``"Cluj"`` for ``CJ 12 ABC``), else None.

>>> plate_county("CJ 10 XYZ")
'Cluj'

## routils.plural

Counting nouns in Romanian: ``un leu``, ``două ore``, ``20 de zile``.

Romanian puts ``de`` between a count and its noun when the last two digits of
the count are 00 or 20..99 (see :func:`routils.numbers.needs_de`), uses the
singular only for exactly one, and makes ``unu``/``doi`` agree with the noun's
gender (``un leu``, ``o oră``; ``doi lei``, ``două ore``).

### `count_noun(n: int, singular: str, plural: str, gender: str = 'm', digits: bool = False) -> str`

Return ``n`` followed by the correctly inflected noun.

With ``digits=True`` the count is written in digits instead of words.

>>> count_noun(1, "leu", "lei")
'un leu'
>>> count_noun(2, "oră", "ore", "f")
'două ore'
>>> count_noun(20, "zi", "zile", "f", digits=True)
'20 de zile'
>>> count_noun(119, "zi", "zile", "f", digits=True)
'119 zile'

## routils.postal

Postal codes of Romania and Moldova.

* Romania: 6 digits (``400001``, Cluj-Napoca). The first two digits give the
  county (:func:`postal_county`): ``01``-``06`` are the sectors of București,
  ``07`` is Ilfov and ``08`` Giurgiu.
* Moldova: ``MD-`` followed by 4 digits, the first one between 2 and 7
  (``MD-2001``, Chișinău). The ``MD`` prefix is optional on input.

### `bucharest_sector(value: str) -> int | None`

Return the București sector (1-6) of a Romanian postal code, or None.

>>> bucharest_sector("030167")
3

### `is_valid_postal_code(value: str, country: str | None = None) -> bool`

Return True if ``value`` is a RO or MD postal code (optionally of ``country``).

### `normalize_postal_code(value: str, country: str | None = None) -> str | None`

Return ``"400001"`` or ``"MD-2001"``; None if invalid.

A bare 4-digit code is treated as Moldovan. Pass ``country`` to require one country.

### `postal_county(value: str) -> str | None`

Return the Romanian county of a postal code, from its first two digits.

>>> postal_county("400001")
'Cluj'
>>> postal_county("030167")
'București'

## routils.roman

Roman numerals, as used in Romanian for centuries, monarchs and chapters.

``secolul al XIX-lea``, ``Carol I``, ``capitolul IV``. :func:`century` writes the
century of a year the way it is said and written in Romanian.

### `century(year: int, roman: bool = True) -> str`

Return the century of ``year`` as written in Romanian.

Years 1901-2000 are the twentieth century; ``roman=False`` spells the
ordinal in words.

>>> century(1859)
'secolul al XIX-lea'
>>> century(2026), century(2000)
('secolul al XXI-lea', 'secolul al XX-lea')
>>> century(101), century(2026, roman=False)
('secolul al II-lea', 'secolul al douăzeci și unulea')
>>> century(50)
'secolul I'

### `from_roman(text: str) -> int | None`

Read a Roman numeral (any case); None if it is not a valid, canonical one.

>>> from_roman("xix"), from_roman("MMXXVI")
(19, 2026)
>>> from_roman("IIII") is None
True

### `to_roman(n: int) -> str`

Write ``n`` (1 to 3999) in Roman numerals.

>>> to_roman(19), to_roman(2026)
('XIX', 'MMXXVI')

## routils.slugs

URL and file-name slugs from Romanian text: ``Ștefan cel Mare, nr. 12`` -> ``stefan-cel-mare-nr-12``.

Diacritics are removed, Moldovan Cyrillic is transliterated first
(``Кишинэу`` -> ``chisinau``) and every run of other characters becomes a single
separator.

### `slugify(text: str, separator: str = '-', max_length: int | None = None) -> str`

Return an ASCII, lowercase slug of ``text``.

With ``max_length`` the slug is cut at a word boundary when possible, so a
word is never split unless it is longer than the limit on its own.

>>> slugify("Ștefan cel Mare și Sfânt, nr. 12")
'stefan-cel-mare-si-sfant-nr-12'
>>> slugify("Кишинэу 2026")
'chisinau-2026'
>>> slugify("Raport anual: venituri și cheltuieli", "_", max_length=20)
'raport_anual'

## routils.vat

VAT (TVA) helpers for Romania and Moldova.

Amount helpers work on :class:`~decimal.Decimal` and round to two decimals
half-up, the way invoices are written. Rates change over time, so every
function takes the rate explicitly; :data:`VAT_RATES` lists the rates in force
since 1 August 2025 (Romania) as a convenience.

A Romanian VAT code is the company's CUI prefixed with ``RO`` (``RO14399840``).

### `add_vat(net: int | str | decimal.Decimal, rate: int | str | decimal.Decimal) -> decimal.Decimal`

Return the gross amount (net + VAT).

>>> add_vat("99.99", 21)
Decimal('120.99')

### `format_vat_code(value: str) -> str`

Return the Romanian VAT code ``RO<CUI>``; raise ValueError if the CUI is invalid.

>>> format_vat_code("1439 9840")
'RO14399840'

### `split_gross(gross: int | str | decimal.Decimal, rate: int | str | decimal.Decimal) -> tuple[decimal.Decimal, decimal.Decimal]`

Split a gross amount into ``(net, vat)``; the two always add up to ``gross``.

>>> split_gross("121", 21)
(Decimal('100.00'), Decimal('21.00'))

### `vat_amount(net: int | str | decimal.Decimal, rate: int | str | decimal.Decimal) -> decimal.Decimal`

Return the VAT due on a net amount.

>>> vat_amount("100", 21)
Decimal('21.00')

### `vat_breakdown(lines: collections.abc.Iterable[tuple[int | str | decimal.Decimal, int | str | decimal.Decimal]], per_line: bool = False) -> list[tuple[decimal.Decimal, decimal.Decimal, decimal.Decimal]]`

Group invoice lines ``(net, rate)`` by rate into ``(rate, net, vat)`` rows, highest rate first.

By default the VAT of each rate is computed once on the summed net amount;
with ``per_line=True`` it is computed on every line and then added, which is
what some invoicing programs do (the totals can differ by a ban or two).

>>> vat_breakdown([("10.01", 21), ("10.01", 21), ("50", 11)])
[(Decimal('21'), Decimal('20.02'), Decimal('4.20')), (Decimal('11'), Decimal('50.00'), Decimal('5.50'))]
>>> vat_breakdown([("0.07", 21)] * 3), vat_breakdown([("0.07", 21)] * 3, per_line=True)
([(Decimal('21'), Decimal('0.21'), Decimal('0.04'))], [(Decimal('21'), Decimal('0.21'), Decimal('0.03'))])

### `vat_rate(country: str, kind: str = 'standard') -> decimal.Decimal`

Return the VAT percent for ``country`` (``"RO"``/``"MD"``) and ``kind``.

>>> vat_rate("RO")
Decimal('21')

## routils.workdays

Working days in Romania and Moldova: weekdays that are not public holidays.

Saturdays and Sundays are days off; so are the holidays from
:mod:`routils.holidays`. One-off government decisions (bridge days moved to a
Saturday, for example) are not included.

### `add_working_days(value: datetime.date, days: int, country: str = 'RO') -> datetime.date`

Move ``days`` working days forward (or backward when negative) from ``value``.

``value`` itself is never counted, so ``days=0`` returns it unchanged.

>>> import datetime
>>> add_working_days(datetime.date(2026, 4, 9), 1)   # Thursday before Easter
datetime.date(2026, 4, 14)
>>> add_working_days(datetime.date(2026, 4, 14), -1)
datetime.date(2026, 4, 9)

### `is_working_day(value: datetime.date, country: str = 'RO') -> bool`

Return ``True`` when ``value`` is a working day in ``country``.

>>> import datetime
>>> is_working_day(datetime.date(2026, 12, 1))   # Ziua Națională
False
>>> is_working_day(datetime.date(2026, 12, 1), "MD")
True

### `next_working_day(value: datetime.date, country: str = 'RO') -> datetime.date`

Return the first working day strictly after ``value``.

>>> import datetime
>>> next_working_day(datetime.date(2026, 12, 24))
datetime.date(2026, 12, 28)

### `working_days_between(start: datetime.date, end: datetime.date, country: str = 'RO') -> int`

Count the working days from ``start`` to ``end``, both included.

>>> import datetime
>>> working_days_between(datetime.date(2026, 12, 1), datetime.date(2026, 12, 31))
21
>>> working_days_between(datetime.date(2026, 12, 1), datetime.date(2026, 12, 31), "MD")
22

### `working_days_in_month(year: int, month: int, country: str = 'RO') -> int`

Count the working days of a month, as used for payroll and timesheets.

>>> working_days_in_month(2026, 12)   # 1 and 25 December are off
21
>>> working_days_in_month(2026, 12, "MD")
22
