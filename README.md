# routils

Small, dependency-free Python utilities for Romanian and Moldovan data.

## Planned

- [x] IDNP (Moldova) validation: `routils.idnp.is_valid_idnp`, `make_idnp`
- [x] IDNO (Moldova, companies) validation: `routils.idno.is_valid_idno`, `md_code_kind`, `make_idno`
- [x] CNP (Romania) validation: `routils.cnp.is_valid_cnp`, `cnp_birth_date`, `cnp_county`, `cnp_sex`, `cnp_age`, `make_cnp` (test fixtures)
- [x] Romanian counties: `routils.counties.COUNTIES`, `county_by_cnp_code`, `county_by_plate_code`, `find_county` (name, plate code or seat), `county_seat` (`Caraș-Severin` -> `Reșița`)
- [x] CUI/CIF (Romania) validation: `routils.cui.is_valid_cui`, `normalize_cui`, `make_cui`
- [x] VAT (RO/MD): `routils.vat.add_vat`, `split_gross`, `vat_amount`, `vat_rate`, `vat_breakdown` (invoice totals per rate), `format_vat_code` (`RO14399840`)
- [x] IBAN validation for MD and RO accounts: `routils.iban.is_valid_iban`, `format_iban`, `iban_bank_code`, `iban_bank_name` (`BTRL` -> Banca Transilvania, `AG` -> maib), `make_iban`, `iban_check_digits`
- [x] Numbers to words in Romanian: `routils.numbers.number_to_words` (with gender agreement), `needs_de`, `words_to_number` (`o mie două sute` -> 1200), `decimal_to_words` (`trei virgulă paisprezece`), `percent_to_words` (`nouăsprezece la sută`)
- [x] Ordinal numbers: `routils.ordinals.ordinal` (`al doilea`, `a doua`, `al 21-lea`)
- [x] Fractions: `routils.fraction.fraction_to_words` (`trei pătrimi`, `doi întregi și o zecime`, `trei sferturi` with `common=True`)
- [x] Roman numerals: `routils.roman.to_roman`, `from_roman`, `century` (`1859` -> `secolul al XIX-lea`)
- [x] Counting nouns: `routils.plural.count_noun` (`două ore`, `20 de zile`)
- [x] Money (RON, MDL, EUR, USD, UAH, GBP, CHF): `routils.money.amount_to_words`, `format_amount` (`1.234,56`), `parse_amount`, `amount_in_full` (`100,00 RON (o sută de lei)`), `split_amount` (installments that add up to the ban)
- [x] Phone numbers (MD/RO): `routils.phone.normalize_phone` (E.164), `format_phone` (international or `national=True`: `069 123 456`, `021 315 1234`), `is_mobile`
- [x] Postal codes (RO/MD): `routils.postal.normalize_postal_code`, `is_valid_postal_code`, `bucharest_sector`, `postal_county` (`400001` -> Cluj)
- [x] Moldovan districts: `routils.districts.DISTRICTS`, `find_district`, `district_seat` (`Dubăsari` -> `Cocieri`)
- [x] Vehicle plates (RO/MD): `routils.plates.is_valid_plate`, `format_plate`, `plate_county`
- [x] Dates and times in Romanian: `routils.dates.format_date`, `format_date_range` (`1–5 decembrie 2026`), `parse_date`, `parse_relative_date` (`mâine`, `peste 3 zile`, `vinerea viitoare`), `add_months`, `age` (full years on a given day), `month_name`, `time_to_words` (`ora două fix`), `parse_time` (`zece fără un sfert` -> 09:45); `întâi decembrie 2026` with `first_as_word=True`
- [x] Durations in Romanian: `routils.durations.format_duration` (`2 ore și 5 minute`, or `2 h 5 min` with `short=True`), `parse_duration` (`1h30m` -> 5400), `format_stay` (`5 zile / 4 nopți`)
- [x] Public holidays (RO/MD): `routils.holidays.holidays`, `is_holiday`, `holiday_name`, `holidays_between`, `next_holiday`, `orthodox_easter`
- [x] Working days (RO/MD): `routils.workdays.is_working_day`, `add_working_days`, `next_working_day`, `working_days_between`, `working_days_in_month` (payroll)
- [x] Legal deadlines (RO/MD): `routils.deadlines.legal_deadline` (days, months, `zile libere` with `procedural=True`, moved past non-working days), `add_months`
- [x] Person names: `routils.names.capitalize_name` (`ION POPESCU-IONESCU` -> `Ion Popescu-Ionescu`), `initials`, `official_name` (`POPESCU Ion`), `split_official_name`
- [x] Diacritics: `routils.diacritics.fix_mojibake`, `normalize_diacritics` (ş/ţ -> ș/ț), `strip_diacritics`
- [x] Slugs: `routils.slugs.slugify` (`Ștefan cel Mare, nr. 12` -> `stefan-cel-mare-nr-12`, Cyrillic too)
- [x] Moldovan Cyrillic to Latin: `routils.cyrillic.cyrillic_to_latin` (`Кишинэу` -> `Chișinău`)

## Usage

```python
from routils import is_valid_cnp, amount_in_full, cyrillic_to_latin

is_valid_cnp("1800101221144")        # True
amount_in_full("1234.5", "MDL")       # 1.234,50 MDL (o mie două sute treizeci și patru de lei și cincizeci de bani)
cyrillic_to_latin("Кишинэу")          # Chișinău
```

The most used functions are exported from `routils` itself; the rest are in the submodules. Full reference: [docs/API.md](docs/API.md).

## Command line

After `pip install .` the same commands are available as `routils <command>`.

```
python -m routils check 1800101221144          # -> CNP
python -m routils words 123.50 --currency MDL   # -> o sută douăzeci și trei de lei și cincizeci de bani
python -m routils translit Кишинэу              # -> Chișinău
python -m routils holidays 2027 --country MD    # -> 2027-01-01  vineri    Anul Nou ...
python -m routils workdays 1.12.2026 31.12.2026 # -> 21
python -m routils ordinal 2 --gender f          # -> a doua
python -m routils vat 121 --gross               # -> net 100,00 / TVA 21% 21,00 / total 121,00
python -m routils slug Ștefan cel Mare          # -> stefan-cel-mare
python -m routils name ION POPESCU-IONESCU      # -> Ion Popescu-Ionescu
python -m routils district hancesti             # -> raion Hîncești, centru: Hîncești
python -m routils check RO91BTRL01301205A12695XX # -> IBAN (Banca Transilvania)
python -m routils iban --make ro BTRL01301205A12695XX  # -> RO91 BTRL 0130 1205 A126 95XX  (Banca Transilvania)
python -m routils cnp 2960229460013           # -> născut: 29 februarie 1996 (30 de ani) / sex: feminin / județ: București, Sectorul 6
python -m routils date 25.12.2026             # -> vineri, 25 decembrie 2026 -- zi liberă (Crăciunul)
python -m routils date vinerea viitoare       # -> the next Friday, with its working-day status
python -m routils deadline 4.12.2026 --days 15 # -> luni, 21 decembrie 2026
python -m routils duration 1h30m              # -> 1 oră și 30 de minute (5400 s)
python -m routils words 20 --currency GBP     # -> douăzeci de lire sterline
python -m routils number o mie două sute      # -> 1200 (and 1234 -> o mie două sute treizeci și patru)
python -m routils roman 1859 --century        # -> secolul al XIX-lea
python -m routils county cs                   # -> județul Caraș-Severin (CS), reședință: Reșița
python -m routils workdays 12.2026            # -> 21
python -m routils phone 069 123 456           # -> +37369123456  +373 69 123 456  069 123 456  (MD, mobil)
python -m routils plate cj12abc               # -> CJ 12 ABC (RO, județul Cluj)
python -m routils postal 030167               # -> 030167 (București, Sectorul 3)
python -m routils time zece fără un sfert     # -> 09:45  ora nouă și patruzeci și cinci de minute
python -m routils age 10.12.2016 --on 4.12.2026 # -> 9 ani la 4 decembrie 2026
python -m routils stay 28.11.2026 3.12.2026   # -> 28 noiembrie – 3 decembrie 2026: 6 zile / 5 nopți (+ holidays inside)
python -m routils split 1.000 3 --currency eur # -> 333,34 EUR / 333,33 EUR / 333,33 EUR
python -m routils words 1.234,56              # -> o mie două sute treizeci și patru de lei și cincizeci și șase de bani
python -m routils holidays --next             # -> vineri, 25 decembrie 2026  Crăciunul (peste 21 de zile)
```

## Development

```
python -m venv .venv
.venv/Scripts/python -m pip install -e .   # optional: installs the `routils` command (same as python -m routils)
.venv/Scripts/python -m pip install pytest   # Windows
.venv/Scripts/python -m pytest              # unit tests + docstring examples
.venv/Scripts/python scripts/gen_docs.py   # regenerate docs/API.md after changing a docstring
.venv/Scripts/python -m pip install pytest-cov && .venv/Scripts/python -m pytest --cov   # 100% line + branch coverage required
.venv/Scripts/python -m pip install mypy && .venv/Scripts/python -m mypy   # type check
.venv/Scripts/python -m pip install ruff && .venv/Scripts/python -m ruff check .   # lint
```

## License

MIT
