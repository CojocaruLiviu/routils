"""URL and file-name slugs from Romanian text: ``Ștefan cel Mare, nr. 12`` -> ``stefan-cel-mare-nr-12``.

Diacritics are removed, Moldovan Cyrillic is transliterated first
(``Кишинэу`` -> ``chisinau``) and every run of other characters becomes a single
separator.
"""

import re

from routils.cyrillic import cyrillic_to_latin
from routils.diacritics import normalize_diacritics, strip_diacritics

_OTHER = re.compile(r"[^a-z0-9]+")


def slugify(text: str, separator: str = "-", max_length: int | None = None) -> str:
    """Return an ASCII, lowercase slug of ``text``.

    With ``max_length`` the slug is cut at a word boundary when possible, so a
    word is never split unless it is longer than the limit on its own.

    >>> slugify("Ștefan cel Mare și Sfânt, nr. 12")
    'stefan-cel-mare-si-sfant-nr-12'
    >>> slugify("Кишинэу 2026")
    'chisinau-2026'
    >>> slugify("Raport anual: venituri și cheltuieli", "_", max_length=20)
    'raport_anual'
    """
    if len(separator) != 1 or separator.isalnum():
        raise ValueError("separator must be a single non-alphanumeric character")
    if max_length is not None and max_length < 1:
        raise ValueError("max_length must be positive")
    ascii_text = strip_diacritics(normalize_diacritics(cyrillic_to_latin(text))).lower()
    slug = _OTHER.sub(separator, ascii_text).strip(separator)
    if max_length is None or len(slug) <= max_length:
        return slug
    cut = slug[: max_length + 1]
    if cut.endswith(separator):
        return cut[:-1]
    head = cut[:max_length].rsplit(separator, 1)[0]
    return head if separator in cut[:max_length] else slug[:max_length]
