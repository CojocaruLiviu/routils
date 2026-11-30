"""Romanian counties (județe): names, vehicle registration codes and CNP county codes.

Each entry is ``(cnp_code, plate_code, name)``. București has CNP code 40 for
the city as a whole and 41-46 for sectors 1-6 (47 and 48 were used for the
former sectors 7 and 8).
"""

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
