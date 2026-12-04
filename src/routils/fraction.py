"""Fractions in Romanian words: ``o doime``, ``trei pătrimi``, ``doi întregi și o zecime``.

Denominators 2 to 10, 100 and 1000 have their own nouns (``doime``,
``treime``, ..., ``zecime``, ``sutime``, ``miime``); they are feminine, so the
numerator agrees: ``o treime``, ``două treimi``, ``douăzeci de sutimi``. With
``common=True`` the everyday words are used for halves and quarters:
``o jumătate``, ``un sfert``, ``trei sferturi``.
"""

from fractions import Fraction

from routils.plural import count_noun

__all__ = ["DENOMINATORS", "fraction_to_words"]

DENOMINATORS = {
    2: ("doime", "doimi"),
    3: ("treime", "treimi"),
    4: ("pătrime", "pătrimi"),
    5: ("cincime", "cincimi"),
    6: ("șesime", "șesimi"),
    7: ("șeptime", "șeptimi"),
    8: ("optime", "optimi"),
    9: ("noime", "noimi"),
    10: ("zecime", "zecimi"),
    100: ("sutime", "sutimi"),
    1000: ("miime", "miimi"),
}


def fraction_to_words(numerator: int | Fraction, denominator: int | None = None, common: bool = False) -> str:
    """Spell ``numerator / denominator`` (or a :class:`~fractions.Fraction`) in Romanian.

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
    """
    if isinstance(numerator, Fraction):
        if denominator is not None:
            raise TypeError("give a Fraction or numerator and denominator, not both")
        numerator, denominator = numerator.numerator, numerator.denominator
    for value in (numerator, denominator):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("numerator and denominator must be ints")
    assert isinstance(denominator, int)  # for mypy: checked just above
    if denominator not in DENOMINATORS and denominator != 1:
        raise ValueError(f"denominator must be one of 1, {', '.join(map(str, DENOMINATORS))}")
    if numerator < 0:
        return "minus " + fraction_to_words(-numerator, denominator, common)
    whole, rest = divmod(numerator, denominator)
    if denominator == 1:
        return count_noun(whole, "întreg", "întregi")
    parts = [count_noun(whole, "întreg", "întregi")] if whole else []
    if rest and common and denominator == 2:
        parts.append("o jumătate")
    elif rest and common and denominator == 4:
        parts.append(count_noun(rest, "sfert", "sferturi", "n"))
    elif rest or not whole:
        parts.append(count_noun(rest, *DENOMINATORS[denominator], "f"))
    return " și ".join(parts)
