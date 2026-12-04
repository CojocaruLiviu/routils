"""Romanian counties (județe): names, vehicle registration codes and CNP county codes.

Each entry is ``(cnp_code, plate_code, name)``. București has CNP code 40 for
the city as a whole and 41-46 for sectors 1-6 (47 and 48 were used for the
former sectors 7 and 8).
"""

import re

from routils.diacritics import normalize_diacritics, strip_diacritics

COUNTIES = [
    (1, "AB", "Alba"),
    (2, "AR", "Arad"),
    (3, "AG", "Argeș"),
    (4, "BC", "Bacău"),
    (5, "BH", "Bihor"),
    (6, "BN", "Bistrița-Năsăud"),
    (7, "BT", "Botoșani"),
    (8, "BV", "Brașov"),
    (9, "BR", "Brăila"),
    (10, "BZ", "Buzău"),
    (11, "CS", "Caraș-Severin"),
    (12, "CJ", "Cluj"),
    (13, "CT", "Constanța"),
    (14, "CV", "Covasna"),
    (15, "DB", "Dâmbovița"),
    (16, "DJ", "Dolj"),
    (17, "GL", "Galați"),
    (18, "GJ", "Gorj"),
    (19, "HR", "Harghita"),
    (20, "HD", "Hunedoara"),
    (21, "IL", "Ialomița"),
    (22, "IS", "Iași"),
    (23, "IF", "Ilfov"),
    (24, "MM", "Maramureș"),
    (25, "MH", "Mehedinți"),
    (26, "MS", "Mureș"),
    (27, "NT", "Neamț"),
    (28, "OT", "Olt"),
    (29, "PH", "Prahova"),
    (30, "SM", "Satu Mare"),
    (31, "SJ", "Sălaj"),
    (32, "SB", "Sibiu"),
    (33, "SV", "Suceava"),
    (34, "TR", "Teleorman"),
    (35, "TM", "Timiș"),
    (36, "TL", "Tulcea"),
    (37, "VS", "Vaslui"),
    (38, "VL", "Vâlcea"),
    (39, "VN", "Vrancea"),
    (40, "B", "București"),
    (51, "CL", "Călărași"),
    (52, "GR", "Giurgiu"),
]

_BY_CNP = {code: name for code, _, name in COUNTIES}
for _sector in range(1, 9):
    _BY_CNP[40 + _sector] = f"București, Sectorul {_sector}"
_BY_PLATE = {plate: name for _, plate, name in COUNTIES}


def county_by_cnp_code(code: int) -> str | None:
    """Return the county name for a CNP county code (1-52), or None if unknown."""
    return _BY_CNP.get(code)


def county_by_plate_code(code: str) -> str | None:
    """Return the county name for a vehicle registration prefix such as ``"CJ"`` or ``"B"``."""
    if not isinstance(code, str):
        return None
    return _BY_PLATE.get(code.strip().upper())


# County seats (reședințe de județ); Ilfov is administered from Buftea.
SEATS = {
    "Alba": "Alba Iulia", "Arad": "Arad", "Argeș": "Pitești", "Bacău": "Bacău", "Bihor": "Oradea",
    "Bistrița-Năsăud": "Bistrița", "Botoșani": "Botoșani", "Brașov": "Brașov", "Brăila": "Brăila",
    "Buzău": "Buzău", "Caraș-Severin": "Reșița", "Cluj": "Cluj-Napoca", "Constanța": "Constanța",
    "Covasna": "Sfântu Gheorghe", "Dâmbovița": "Târgoviște", "Dolj": "Craiova", "Galați": "Galați",
    "Gorj": "Târgu Jiu", "Harghita": "Miercurea Ciuc", "Hunedoara": "Deva", "Ialomița": "Slobozia",
    "Iași": "Iași", "Ilfov": "Buftea", "Maramureș": "Baia Mare", "Mehedinți": "Drobeta-Turnu Severin",
    "Mureș": "Târgu Mureș", "Neamț": "Piatra Neamț", "Olt": "Slatina", "Prahova": "Ploiești",
    "Satu Mare": "Satu Mare", "Sălaj": "Zalău", "Sibiu": "Sibiu", "Suceava": "Suceava",
    "Teleorman": "Alexandria", "Timiș": "Timișoara", "Tulcea": "Tulcea", "Vaslui": "Vaslui",
    "Vâlcea": "Râmnicu Vâlcea", "Vrancea": "Focșani", "București": "București", "Călărași": "Călărași",
    "Giurgiu": "Giurgiu",
}


def _key(text: str) -> str:
    text = strip_diacritics(normalize_diacritics(text)).lower().strip()
    text = re.sub(r"^(?:judetul|jud\.|municipiul|mun\.)\s*", "", text)
    return re.sub(r"[\s-]+", " ", text)


_BY_KEY = {_key(name): entry for entry in COUNTIES for name in (entry[2], SEATS[entry[2]])}


def find_county(text: str) -> tuple[int, str, str] | None:
    """Find a county by name, plate code or seat, ignoring diacritics and case.

    Returns the ``(cnp_code, plate_code, name)`` entry, or None.

    >>> find_county("judetul Timis")
    (35, 'TM', 'Timiș')
    >>> find_county("cj")
    (12, 'CJ', 'Cluj')
    >>> find_county("Târgu Mureș")
    (26, 'MS', 'Mureș')
    """
    if not isinstance(text, str):
        return None
    code = text.strip().upper()
    for entry in COUNTIES:
        if entry[1] == code:
            return entry
    return _BY_KEY.get(_key(text))


def county_seat(text: str) -> str | None:
    """Return the seat of a county given by name, plate code or seat.

    >>> county_seat("Caras Severin")
    'Reșița'
    """
    entry = find_county(text)
    return SEATS[entry[2]] if entry else None
