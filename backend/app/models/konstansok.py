"""A DB-ben es a kodban kozosen hasznalt, rogzitett ertekek."""

FAZISOK = ("menstruacio", "follikularis", "ovulacio", "lutealis")

INTENZITASOK = ("alacsony", "kozepes", "magas")

# elsodleges izomcsoport; az 'egesz_test' a joga, nyujtas, seta, HIIT gyakorlatoke
TARGETEK = (
    "vall",
    "mell",
    "has",
    "hat",
    "farizom",
    "combfeszito",
    "combhajlito",
    "vadli",
    "karok",
    "egesz_test",
)

VISSZAJELZES_TIPUSOK = ("recept", "edzesterv")

ERTEKELESEK = ("tetszik", "nem_tetszik")

ESZKOZOK = ("kezisulyzo", "edzoterem", "gumi_szalag", "yoga_tegla", "ugralo_kotel")

CELOK = ("fogyas", "tomegnoveles", "altalanos")


def in_lista(oszlop: str, ertekek: tuple[str, ...]) -> str:
    """CHECK-feltetel szovegkent, pl. "fazis IN ('a', 'b')"."""
    lista = ", ".join(f"'{e}'" for e in ertekek)
    return f"{oszlop} IN ({lista})"