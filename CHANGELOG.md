# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [0.8.0] - 2026-12-04

### Added
- A `routils` console command (same as `python -m routils`), keywords, classifiers and project URLs in `pyproject.toml`.
- New functions exported from the package root: `parse_time`, `age`, `vat_breakdown`.
- `routils.dates.parse_time`: `14:30`, `nouă și jumătate`, `zece fără un sfert`; reads back `time_to_words`.
- `routils.dates.age`: age in full years on a given day; `cnp_age` uses it.
- `routils.durations.format_duration(..., short=True)`: `2 h 5 min`.
- `routils.vat.vat_breakdown`: invoice totals per VAT rate (`per_line=True` for line-by-line rounding).
- Command line: `time`, `age`, `stay`, `split` commands and `holidays --next`.

### Fixed
- The `words` command accepts Romanian amounts (`1.234,56`, `1 500 lei`), like `vat` and `split`.
- `cnp_age` returns None for a day before the birth instead of a negative age.

## [0.7.0] - 2026-12-04

### Added
- New functions exported from the package root: `words_to_number`, `fraction_to_words`, `find_county`, `county_seat`,
  `postal_county`, `format_stay`, `split_amount`, `official_name`, `holidays_between`, `next_holiday`,
  `working_days_in_month`.
- `routils.numbers.words_to_number`: `o mie două sute treizeci și patru` -> 1234.
- `routils.fraction.fraction_to_words`: `trei pătrimi`, `doi întregi și o zecime`, `trei sferturi` with `common=True`.
- `routils.counties`: county seats (`SEATS`), `find_county` (name, plate code or seat) and `county_seat`.
- `routils.holidays`: `holidays_between` and `next_holiday`.
- `routils.workdays.working_days_in_month`.
- `routils.durations.format_stay`: `5 zile / 4 nopți`.
- `routils.money.split_amount`: installments that add up exactly.
- `routils.names`: `official_name` (`POPESCU Ion`) and `split_official_name`.
- `routils.phone.format_phone(..., national=True)`: `069 123 456`.
- `routils.postal.postal_county`: the county of a Romanian postal code.
- Command line: `number`, `roman`, `county`, `phone`, `plate` and `postal` commands; `workdays 12.2026` counts a month.

### Fixed
- Bucharest phone numbers are grouped with their two-digit area code (`+40 21 315 1234`).
- The `routils.postal` docstring said codes starting with `08` were Ilfov; they are Giurgiu.

## [0.6.0] - 2026-12-04

### Added
- New functions exported from the package root: `legal_deadline`, `format_date_range`, `parse_relative_date`,
  `decimal_to_words`, `percent_to_words`, `to_roman`, `from_roman`, `century`, `cnp_sex`, `cnp_age`, `parse_duration`.
- `amount_to_words` and the `words` command support `GBP` (lire sterline / pence) and `CHF` (franci elvețieni / centimi);
  `parse_amount` accepts the `GBP`, `£` and `CHF` suffixes.
- `routils.durations.parse_duration`: `2 ore și 5 minute`, `1h30m`, `1:30` -> seconds.
- `routils.roman`: `to_roman`, `from_roman` and `century` (`1859` -> `secolul al XIX-lea`).
- `routils.numbers.decimal_to_words` (`3,14` -> `trei virgulă paisprezece`) and `percent_to_words`.
- `routils.deadlines.legal_deadline`: legal terms in days or months, free days with `procedural=True`,
  moved past weekends and public holidays.
- `routils.dates`: `format_date_range` (`1–5 decembrie 2026`), `parse_relative_date` (`mâine`, `peste 3 zile`,
  `vinerea viitoare`) and `add_months` (moved from `routils.deadlines`, still importable there).
- `routils.cnp`: `cnp_sex`, `cnp_age`, `make_cnp`; `routils.cui.make_cui`; `routils.idnp.make_idnp`,
  `make_md_code`; `routils.idno.make_idno` -- valid codes for test fixtures.
- Command line: `duration`, `iban` (`--make`), `deadline`, `cnp` and `date` commands.

### Fixed
- The `cnp` command writes the age with `de` when Romanian needs it (`30 de ani`).

## [0.5.0] - 2026-12-02

### Added
- New functions exported from the package root: `iban_bank_name`, `find_district`.
- `routils.iban.iban_bank_name` and `RO_BANKS`: the bank behind a Romanian IBAN (`BTRL` -> Banca Transilvania).
- `routils.iban.MD_BANKS`: `iban_bank_name` also knows the Moldovan banks (`AG` -> Moldova Agroindbank).
- `routils.districts`: the 32 districts of Moldova, the municipalities and Găgăuzia, with `find_district` and `district_seat`.
- `amount_to_words` and the `words` command support `USD` (dolari / cenți) and `UAH` (grivne / copeici);
  `parse_amount` accepts the `USD`, `$`, `UAH` and `₴` suffixes.
- `format_date(..., first_as_word=True)` writes the first of the month as `întâi decembrie 2026`;
  `parse_date` reads it back (`întâi`/`întîi`).
- Command line: `vat` prints net, VAT and total (`--gross`, `--reduced`, `--rate`, `--country`).
- Command line: `slug` and `name` (`--initials`); `check` names the bank of RO and MD IBANs;
  `district` looks up a Moldovan district (or lists them all).

### Fixed
- The command line no longer crashes with `UnicodeEncodeError` when its output is piped on Windows
  (cp1252 cannot encode `ș`/`ț`); stdout is switched to UTF-8.

## [0.4.0] - 2026-12-01

### Added
- `routils.holidays`: public holidays of Romania and Moldova (`holidays`, `is_holiday`, `holiday_name`) and `orthodox_easter`.
- `routils.workdays`: `is_working_day`, `add_working_days`, `next_working_day`, `working_days_between`.
- `routils.ordinals.ordinal`: `primul`, `al doilea`, `a doua`, `al 21-lea`.
- `routils.names`: `capitalize_name` (`ION POPESCU-IONESCU` -> `Ion Popescu-Ionescu`) and `initials`.
- `routils.slugs.slugify`: ASCII slugs from Romanian and Moldovan Cyrillic text.
- Command line: `holidays`, `workdays` and `ordinal` commands.
- New functions exported from the package root: `is_holiday`, `is_working_day`, `add_working_days`,
  `working_days_between`, `ordinal`, `capitalize_name`, `slugify`.

### Fixed
- The coverage data file is no longer tracked in git.

## [0.3.0] - 2026-11-30

### Added
- `routils.plural.count_noun`: counting nouns with gender agreement and the `de` rule, in words or digits.
- `routils.durations.format_duration`: `1 zi, 3 ore și 20 de minute`.
- `routils.vat`: VAT amounts, gross/net split and RO VAT codes; RO 21%/11% and MD 20%/8% rates.
- `routils.cyrillic.cyrillic_to_latin`: Moldovan Cyrillic to Latin.
- `routils.money`: `format_amount` / `parse_amount` (`1.234,56`) and `amount_in_full`.
- `routils.iban`: `make_iban` and `iban_check_digits`.
- `routils.dates.time_to_words`: `ora două fix`.
- Command line interface: `python -m routils check|words|translit`.
- The most used functions are exported from the `routils` package root.
- Generated API reference in `docs/API.md`.

### Changed
- `parse_date` accepts any month-name prefix of three or more letters (`mart.`, `febr`) and ISO dates.
- `routils.money.count_noun` moved to `routils.plural` (still importable from `routils.money`).
- CI runs doctests, ruff and requires 100% line and branch coverage.

## [0.2.0] - 2026-11-30

### Added
- `routils.phone`: MD/RO phone numbers to E.164, readable formatting, mobile check.
- `routils.counties`: the 42 Romanian counties with CNP codes and plate prefixes.
- `routils.cnp.cnp_county`.
- `routils.dates`: Romanian date formatting and parsing.
- `routils.plates`: RO/MD vehicle registration plates.
- `routils.postal`: RO/MD postal codes and București sectors.
- PEP 561 `py.typed` marker; full type hints checked by `mypy --strict` in CI.

## [0.1.0] - 2026-11-26

### Added
- `routils.idnp` and `routils.idno`: Moldovan personal and company codes.
- `routils.cnp` and `routils.cui`: Romanian personal and company codes.
- `routils.iban`: IBAN validation with MD/RO specifics.
- `routils.numbers` and `routils.money`: numbers and money amounts in Romanian words.
- `routils.diacritics`: mojibake repair, comma-below normalization, diacritic stripping.
