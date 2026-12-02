"""Administrative units of the Republic of Moldova: 32 districts (raioane),
the municipalities with district status and the autonomous territorial unit
of Găgăuzia.

Each entry is ``(name, kind, seat)`` where ``kind`` is ``"raion"``,
``"municipiu"`` or ``"UTA"``. Names use the official Moldovan spelling with
``î`` inside words (``Hîncești``, ``Rîșcani``); lookups also accept ``â``,
missing diacritics, any case and a leading ``raionul``/``municipiul``.
"""

import re

from routils.diacritics import normalize_diacritics, strip_diacritics

__all__ = ["DISTRICTS", "district_seat", "find_district"]

DISTRICTS = [
    ("Anenii Noi", "raion", "Anenii Noi"),
    ("Basarabeasca", "raion", "Basarabeasca"),
    ("Briceni", "raion", "Briceni"),
    ("Cahul", "raion", "Cahul"),
    ("Cantemir", "raion", "Cantemir"),
    ("Călărași", "raion", "Călărași"),
    ("Căușeni", "raion", "Căușeni"),
    ("Cimișlia", "raion", "Cimișlia"),
    ("Criuleni", "raion", "Criuleni"),
    ("Dondușeni", "raion", "Dondușeni"),
    ("Drochia", "raion", "Drochia"),
    ("Dubăsari", "raion", "Cocieri"),
    ("Edineț", "raion", "Edineț"),
    ("Fălești", "raion", "Fălești"),
    ("Florești", "raion", "Florești"),
    ("Glodeni", "raion", "Glodeni"),
    ("Hîncești", "raion", "Hîncești"),
    ("Ialoveni", "raion", "Ialoveni"),
    ("Leova", "raion", "Leova"),
    ("Nisporeni", "raion", "Nisporeni"),
    ("Ocnița", "raion", "Ocnița"),
    ("Orhei", "raion", "Orhei"),
    ("Rezina", "raion", "Rezina"),
    ("Rîșcani", "raion", "Rîșcani"),
    ("Sîngerei", "raion", "Sîngerei"),
    ("Soroca", "raion", "Soroca"),
    ("Strășeni", "raion", "Strășeni"),
    ("Șoldănești", "raion", "Șoldănești"),
    ("Ștefan Vodă", "raion", "Ștefan Vodă"),
    ("Taraclia", "raion", "Taraclia"),
    ("Telenești", "raion", "Telenești"),
    ("Ungheni", "raion", "Ungheni"),
    ("Chișinău", "municipiu", "Chișinău"),
    ("Bălți", "municipiu", "Bălți"),
    ("Bender", "municipiu", "Bender"),
    ("Găgăuzia", "UTA", "Comrat"),
]

# ``â`` written without its diacritic is ``a``, which no longer matches ``î`` -> ``i``.
_ASCII_A = {"hancesti": "hincesti", "rascani": "riscani", "sangerei": "singerei"}
_PREFIX = re.compile(r"^(?:raionul|r-nul|r\.|municipiul|mun\.|uta)\s*")


def _key(name: str) -> str:
    text = normalize_diacritics(name).strip().lower().replace("â", "î")
    text = _PREFIX.sub("", strip_diacritics(text))
    text = re.sub(r"[\s-]+", " ", text)
    return _ASCII_A.get(text, text)


_BY_KEY = {_key(entry[0]): entry for entry in DISTRICTS}


def find_district(name: str) -> tuple[str, str, str] | None:
    """Return the ``(name, kind, seat)`` entry for a district name, or None.

    >>> find_district("raionul hancesti")
    ('Hîncești', 'raion', 'Hîncești')
    >>> find_district("Gagauzia")
    ('Găgăuzia', 'UTA', 'Comrat')
    """
    if not isinstance(name, str):
        return None
    return _BY_KEY.get(_key(name))


def district_seat(name: str) -> str | None:
    """Return the seat (centrul raional) of a district, e.g. ``Cocieri`` for Dubăsari.

    >>> district_seat("Dubasari")
    'Cocieri'
    """
    entry = find_district(name)
    return entry[2] if entry else None
