"""Transliteration of Moldovan Cyrillic (used until 1989) to the Latin alphabet.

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
"""

import re

_SIMPLE = {
    "а": "a", "б": "b", "в": "v", "д": "d", "е": "e", "ж": "j", "з": "z", "и": "i", "й": "i",
    "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "h", "ц": "ț", "ш": "ș", "щ": "șt", "ь": "i", "э": "ă", "ю": "iu", "ё": "io",
}
_FRONT = set("еиьяюй")
_VOWELS = set("аеиоуыэюяё")
_HARD = {"к": ("c", "ch"), "г": ("g", "gh")}
_SOFT = {"ч": ("ci", "c"), "ӂ": ("gi", "g"), "џ": ("gi", "g")}
_WORD = re.compile(r"[а-яёӂџА-ЯЁӁЏ]+")


def _word(word: str) -> str:
    low = word.lower()
    out = []
    for i, ch in enumerate(low):
        nxt = low[i + 1] if i + 1 < len(low) else ""
        prev = low[i - 1] if i else ""
        if ch in _HARD:
            out.append(_HARD[ch][nxt in _FRONT])
        elif ch in _SOFT:
            out.append(_SOFT[ch][nxt in _FRONT])
        elif ch == "я":
            out.append("ia" if not prev or prev in _VOWELS or prev in _HARD or prev == "ь" else "ea")
        elif ch == "ы":
            out.append("î" if i == 0 or i == len(low) - 1 else "â")
        else:
            out.append(_SIMPLE.get(ch, ch))
    text = "".join(out)
    if len(word) > 1 and word.isupper():
        return text.upper()
    if word[0].isupper():
        return text[0].upper() + text[1:]
    return text


def cyrillic_to_latin(text: str) -> str:
    """Transliterate Moldovan Cyrillic text to the Romanian Latin alphabet.

    >>> cyrillic_to_latin("Република Молдова, Кишинэу")
    'Republica Moldova, Chișinău'
    >>> cyrillic_to_latin("Штефан чел Маре")
    'Ștefan cel Mare'
    """
    if not isinstance(text, str):
        raise TypeError("expected a string")
    return _WORD.sub(lambda m: _word(m.group()), text)
