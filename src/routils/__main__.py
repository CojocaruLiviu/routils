"""Command line interface: ``python -m routils <command> ...``.

Commands:

* ``check VALUE`` -- say which identifiers ``VALUE`` is valid as (CNP, IDNP,
  IDNO, CUI, IBAN, phone, plate, postal code); exit status 1 if none.
* ``words AMOUNT [--currency RON|MDL|EUR]`` -- spell a money amount.
* ``translit TEXT`` -- Moldovan Cyrillic to Latin.
"""

import argparse
import sys
from collections.abc import Callable, Sequence

from routils.cnp import is_valid_cnp
from routils.cui import is_valid_cui
from routils.cyrillic import cyrillic_to_latin
from routils.iban import is_valid_iban
from routils.idno import is_valid_idno
from routils.idnp import is_valid_idnp
from routils.money import CURRENCIES, amount_to_words
from routils.phone import normalize_phone
from routils.plates import is_valid_plate
from routils.postal import is_valid_postal_code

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


def identify(value: str) -> list[str]:
    """Return the names of the identifier kinds ``value`` is valid as."""
    return [name for name, check in CHECKS if check(value)]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="routils", description="Utilities for Romanian and Moldovan data.")
    sub = parser.add_subparsers(dest="command", required=True)
    p_check = sub.add_parser("check", help="identify and validate a code or number")
    p_check.add_argument("value")
    p_words = sub.add_parser("words", help="spell a money amount in Romanian")
    p_words.add_argument("amount")
    p_words.add_argument("--currency", default="RON", choices=sorted(CURRENCIES))
    p_tr = sub.add_parser("translit", help="Moldovan Cyrillic to Latin")
    p_tr.add_argument("text", nargs="+")
    args = parser.parse_args(argv)

    if args.command == "check":
        kinds = identify(args.value)
        print(", ".join(kinds) if kinds else "not a valid identifier")
        return 0 if kinds else 1
    if args.command == "words":
        try:
            print(amount_to_words(args.amount, args.currency))
        except (ArithmeticError, ValueError):
            parser.error(f"invalid amount: {args.amount!r}")
        return 0
    print(cyrillic_to_latin(" ".join(args.text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
