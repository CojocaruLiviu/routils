"""Counting nouns in Romanian: ``un leu``, ``două ore``, ``20 de zile``.

Romanian puts ``de`` between a count and its noun when the last two digits of
the count are 00 or 20..99 (see :func:`routils.numbers.needs_de`), uses the
singular only for exactly one, and makes ``unu``/``doi`` agree with the noun's
gender (``un leu``, ``o oră``; ``doi lei``, ``două ore``).
"""

from routils.numbers import GENDERS, needs_de, number_to_words


def count_noun(n: int, singular: str, plural: str, gender: str = "m", digits: bool = False) -> str:
    """Return ``n`` followed by the correctly inflected noun.

    With ``digits=True`` the count is written in digits instead of words.

    >>> count_noun(1, "leu", "lei")
    'un leu'
    >>> count_noun(2, "oră", "ore", "f")
    'două ore'
    >>> count_noun(20, "zi", "zile", "f", digits=True)
    '20 de zile'
    >>> count_noun(119, "zi", "zile", "f", digits=True)
    '119 zile'
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("expected an int")
    if gender not in GENDERS:
        raise ValueError(f"gender must be one of {GENDERS}")
    if n == 1:
        if digits:
            return f"1 {singular}"
        return ("o " if gender == "f" else "un ") + singular
    count = str(n) if digits else number_to_words(n, gender)
    return f"{count} de {plural}" if needs_de(n) else f"{count} {plural}"
