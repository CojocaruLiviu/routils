# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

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
