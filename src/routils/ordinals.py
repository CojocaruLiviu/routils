"""Ordinal numbers in Romanian: ``primul``, ``al doilea``, ``a doua``, ``al 21-lea``.

The ordinal is built from the cardinal (:func:`routils.numbers.number_to_words`)
by changing its last word: the masculine/neuter form is ``al`` + cardinal +
``-lea`` (``al optulea``, ``al o sutălea``), the feminine form is ``a`` +
cardinal + ``-a`` (``a opta``, ``a o suta``). One is ``primul`` / ``prima``,
except at the end of a compound number (``al douăzeci și unulea``,
``a douăzeci și una``).
"""

from routils.numbers import GENDERS, number_to_words

LIMIT = 1_000_000

# Last words whose ordinal ending is not the regular one.
_MASCULINE = {"mie": "miilea"}
_FEMININE = {"una": "una", "trei": "treia", "sute": "suta", "mie": "mia", "mii": "mia"}


def _masculine(word: str) -> str:
    if word in _MASCULINE:
        return _MASCULINE[word]
    return word + ("lea" if word[-1] in "aeiouă" else "ulea")


def _feminine(word: str) -> str:
    if word in _FEMININE:
        return _FEMININE[word]
    if word.endswith("ă"):
        return word[:-1] + "a"
    if word[-1] in "ei":
        return word[:-1] + "ea" if word.endswith("i") else word + "a"
    return (word[:-1] if word.endswith("u") else word) + "a"


def ordinal(n: int, gender: str = "m", digits: bool = False) -> str:
    """Return the Romanian ordinal of ``n`` (1 to 999 999).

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
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("expected an int")
    if gender not in GENDERS:
        raise ValueError(f"gender must be one of {GENDERS}")
    if not 1 <= n < LIMIT:
        raise ValueError(f"n must be between 1 and {LIMIT - 1}")
    feminine = gender == "f"
    if n == 1:
        return "prima" if feminine else "primul"
    if digits:
        return f"a {n}-a" if feminine else f"al {n}-lea"
    *head, last = number_to_words(n, "f" if feminine else "m").split(" ")
    last = _feminine(last) if feminine else _masculine(last)
    return ("a " if feminine else "al ") + " ".join([*head, last])
