"""Person names: ``ION POPESCU-IONESCU`` -> ``Ion Popescu-Ionescu``.

Names exported from registries and forms often arrive in capitals, in
lowercase or with old cedilla diacritics. :func:`capitalize_name` fixes the
letter case of every part (also after ``-`` and ``'``), keeps particles such as
``de`` or ``van`` lowercase inside a name and normalizes ``ş``/``ţ`` to ``ș``/``ț``.
"""

import re

from routils.diacritics import normalize_diacritics

PARTICLES = frozenset({"de", "la", "din", "da", "di", "del", "della", "du", "van", "von", "der", "den"})

_SPLIT = re.compile(r"([-'\u2019])")  # hyphen, apostrophe, typographic apostrophe


def _word(word: str) -> str:
    return "".join(part.capitalize() for part in _SPLIT.split(word))


def capitalize_name(value: str) -> str:
    """Return ``value`` with each part of the name capitalized.

    Extra whitespace is collapsed; particles stay lowercase unless they start the name.

    >>> capitalize_name("ION POPESCU-IONESCU")
    'Ion Popescu-Ionescu'
    >>> capitalize_name("  ŞTEFAN   ŢURCANU ")
    'Ștefan Țurcanu'
    >>> capitalize_name("MARIA DE LA VRANCEA")
    'Maria de la Vrancea'
    >>> capitalize_name("o'brien")
    "O'Brien"
    """
    words = normalize_diacritics(value).lower().split()
    return " ".join(w if i and w in PARTICLES else _word(w) for i, w in enumerate(words))


def initials(value: str) -> str:
    """Return the initials of a name, one per word and per hyphenated part.

    Particles are skipped.

    >>> initials("ion popescu-ionescu")
    'I.P.I.'
    >>> initials("Maria de la Vrancea")
    'M.V.'
    """
    letters = [
        part[0].upper()
        for word in value.split()
        if word.lower() not in PARTICLES
        for part in word.split("-")
        if part
    ]
    return "".join(f"{letter}." for letter in letters)


def official_name(first: str, last: str) -> str:
    """Write a name the way Romanian and Moldovan registries do: surname in capitals first.

    >>> official_name("ion", "popescu-ionescu")
    'POPESCU-IONESCU Ion'
    >>> official_name("Ana Maria", "ţurcanu")
    'ȚURCANU Ana Maria'
    """
    surname = normalize_diacritics(" ".join(last.split())).upper()
    return f"{surname} {capitalize_name(first)}".strip()


def split_official_name(value: str) -> tuple[str, str] | None:
    """Split ``POPESCU Ion`` (surname in capitals) into ``(first, last)``, nicely capitalized.

    The surname is the run of all-capital words; it may come first or last.
    Returns None when the capitals do not mark a surname (all words capitalized
    the same way, or capitals in the middle).

    >>> split_official_name("POPESCU-IONESCU Ion")
    ('Ion', 'Popescu-Ionescu')
    >>> split_official_name("Ana Maria ȚURCANU")
    ('Ana Maria', 'Țurcanu')
    """
    words = normalize_diacritics(value).split()
    upper = [len(w) > 1 and w.isupper() for w in words]
    if all(upper) or not any(upper):
        return None
    count = upper.index(False) if upper[0] else len(upper) - upper[::-1].index(False)
    surname, first = (words[:count], words[count:]) if upper[0] else (words[count:], words[:count])
    if not all(w.isupper() and len(w) > 1 for w in surname) or any(w.isupper() and len(w) > 1 for w in first):
        return None
    return capitalize_name(" ".join(first)), capitalize_name(" ".join(surname))
