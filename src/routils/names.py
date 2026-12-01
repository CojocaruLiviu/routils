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
