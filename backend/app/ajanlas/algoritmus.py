# az ajanlo algoritmus: tiszta fuggvenyek, nincs adatbazis, sima ertekekkel tesztelheto
# gyakorlat: olyan objektum, aminek van id, nev, eszkoz, intenzitas es target attributuma
# egy nap: {"datum", "tipus", "fazis", "indoklas": [szoveg], "gyakorlatok": [{...}]}
# minden indoklas szovege a szabaly azonositojaval kezdodik (R1...R10, lasd SZABALYOK)
from datetime import date, timedelta

from app.ajanlas.szabalyok import (
    ALAP_CEL,
    CEL_NEV,
    CEL_PARAMETEREK,
    EDZESNAP_JELEK,
    ENERGIA_ALACSONY,
    FAZIS_INTENZITAS,
    FAZIS_NEV,
    GYAKORLAT_TARGETENKENT,
    INTENZITAS_NEV,
    ISMETLES_BUNTETES,
    KEDVELTSEG_HATAR,
    NAP_FELOSZTAS,
    PONTOK,
    TARGET_NEV,
    UTEMEZES,
)
from app.models.konstansok import INTENZITASOK


def _nevek(intenzitasok: tuple[str, ...], elvalaszto: str = ", ") -> str:
    return elvalaszto.join(INTENZITAS_NEV[i] for i in intenzitasok)


# R1: heti utemezes - (datum, tipus, jel) harmasok; az edzesnapok sorban kapjak az A / B / C jelet
def het_napjai(kezdo: date) -> list[tuple[date, str, str | None]]:
    jelek = iter(EDZESNAP_JELEK)
    napok = []
    for i, tipus in enumerate(UTEMEZES):
        jel = next(jelek) if tipus == "edzes" else None
        napok.append((kezdo + timedelta(days=i), tipus, jel))
    return napok


# R2, R8: engedett intenzitasok (az elso az elonyben reszesitett) es az indoklasuk
def engedett_intenzitas(fazis: str, energia: int | None) -> tuple[tuple[str, ...], list[str]]:
    intenzitasok = FAZIS_INTENZITAS[fazis]
    indoklas = [f"R2: {FAZIS_NEV[fazis].capitalize()} fázis, engedett intenzitás: {_nevek(intenzitasok)}."]

    if energia is not None and energia <= ENERGIA_ALACSONY:
        # minden intenzitas egy szinttel alacsonyabb (az alacsony alatt nincs tovabb), az ismetlodes kimarad
        lejjebb = tuple(dict.fromkeys(INTENZITASOK[max(INTENZITASOK.index(i) - 1, 0)] for i in intenzitasok))
        if lejjebb != intenzitasok:
            indoklas.append(f"R8: Alacsony napi energiaszint ({energia}/5), ezért az intenzitás egy fokkal csökkent: "
                            f"{_nevek(lejjebb)}.")
            intenzitasok = lejjebb
    return intenzitasok, indoklas


# R6: pont = intenzitas-illeszkedes (0..2) + kedveltseg (-3..3) - ismetles (1, ha mar szerepelt)
def pontszam(gyakorlat, intenzitasok: tuple[str, ...], kedveltseg: dict[int, int], hasznalt: set[int]) -> tuple[int, str]:
    illeszkedes = 0
    if gyakorlat.intenzitas in intenzitasok:
        illeszkedes = PONTOK[intenzitasok.index(gyakorlat.intenzitas)]
    kedv = max(-KEDVELTSEG_HATAR, min(KEDVELTSEG_HATAR, kedveltseg.get(gyakorlat.id, 0)))
    ismetles = -ISMETLES_BUNTETES if gyakorlat.id in hasznalt else 0
    pont = illeszkedes + kedv + ismetles
    return pont, (f"R6: {gyakorlat.nev}: {pont} pont (intenzitás-illeszkedés {illeszkedes:+d}, "
                  f"kedveltség {kedv:+d}, ismétlés {ismetles:+d}).")


# R5, R10: egy izomcsoport gyakorlatai - ([(gyakorlat, indoklas)], a csoport szintu indoklasok)
def csoport_gyakorlatai(elerheto: list, target: str, intenzitasok: tuple[str, ...], kedveltseg: dict[int, int],
                        hasznalt: set[int]) -> tuple[list[tuple], list[str]]:
    nev = TARGET_NEV[target].capitalize()
    sajat = [g for g in elerheto if g.target == target]
    jeloltek = [g for g in sajat if g.intenzitas in intenzitasok]
    indoklas = []

    if not jeloltek:
        # R5: a legkozelebbi masik intenzitas, ahol van gyakorlat; elobb az alacsonyabbak, utana a magasabbak
        legalacsonyabb = min(INTENZITASOK.index(i) for i in intenzitasok)
        legmagasabb = max(INTENZITASOK.index(i) for i in intenzitasok)
        tartalek = list(INTENZITASOK[:legalacsonyabb])[::-1] + list(INTENZITASOK[legmagasabb + 1:])
        for masik in tartalek:
            jeloltek = [g for g in sajat if g.intenzitas == masik]
            if jeloltek:
                indoklas.append(f"R5: {nev}: nincs {_nevek(intenzitasok, ' vagy ')} intenzitású gyakorlat, "
                                f"ezért a legközelebbi elérhető szint jött: {INTENZITAS_NEV[masik]}.")
                break

    if not jeloltek:
        return [], [f"R10: {nev}: nincs elérhető gyakorlat, ezért ez az izomcsoport kimarad."]

    # legtobb pont elol, egyenlo pontnal a kisebb id (az id egyedi, ezert a gyakorlatokat nem hasonlitja ossze)
    pontozott = []
    for gyakorlat in jeloltek:
        pont, szoveg = pontszam(gyakorlat, intenzitasok, kedveltseg, hasznalt)
        pontozott.append((-pont, gyakorlat.id, gyakorlat, szoveg))
    pontozott.sort()
    return [(g, szoveg) for _, _, g, szoveg in pontozott[:GYAKORLAT_TARGETENKENT]], indoklas


# R1, R2, R3, R5, R6, R7, R8, R10: egy edzesnap
def edzesnap(datum: date, jel: str, fazis: str, energia: int | None, cel_nev: str | None, elerheto: list,
             kedveltseg: dict[int, int], hasznalt: set[int]) -> dict:
    intenzitasok, indoklas = engedett_intenzitas(fazis, energia)
    csoportok = NAP_FELOSZTAS[jel]
    cel = cel_nev if cel_nev in CEL_PARAMETEREK else ALAP_CEL  # R7
    p = CEL_PARAMETEREK[cel]
    indoklas = [
        f"R1: Edzésnap ({jel}) a heti ütemezés szerint.",
        *indoklas,
        f"R3: {jel}-nap izomcsoportjai: {', '.join(TARGET_NEV[t] for t in csoportok)}.",
        f"R7: Cél: {CEL_NEV[cel]}: {p['sorozat']} sorozat × {p['ismetles']} ismétlés, {p['pihenoido_mp']} mp pihenő.",
    ]

    gyakorlatok = []
    for target in csoportok:
        talalatok, csoport_indoklas = csoport_gyakorlatai(elerheto, target, intenzitasok, kedveltseg, hasznalt)
        indoklas += csoport_indoklas
        for g, szoveg in talalatok:
            gyakorlatok.append({"id": g.id, "nev": g.nev, "izomcsoport": g.target, "intenzitas": g.intenzitas,
                                "eszkoz": g.eszkoz, "sorozat": p["sorozat"], "ismetles": p["ismetles"],
                                "pihenoido_mp": p["pihenoido_mp"], "indoklas": szoveg})
    return {"datum": datum, "tipus": "edzes", "fazis": fazis, "indoklas": indoklas, "gyakorlatok": gyakorlatok}


# a het: fazisok = {datum: fazis} a het mind a 7 napjara (kivulrol kapja, igy fuggetlen a fazisbecslestol)
def heti_terv(kezdo: date, fazisok: dict[date, str], gyakorlatok: list, eszkozok: list[str],
              cel_nev: str | None = None, kedveltseg: dict[int, int] | None = None,
              elozo_het: set[int] | None = None, energiak: dict[date, int] | None = None) -> list[dict]:
    kedveltseg = kedveltseg or {}
    energiak = energiak or {}
    hasznalt = set(elozo_het or ())  # az elozo heti es a heten mar kivalasztott gyakorlatok (R6 ismetles)

    # R4: az eszkoz nelkuli es a felhasznalo eszkozeivel vegezheto gyakorlatok; az edzoteremben kezisulyzo is van
    van = set(eszkozok)
    if "edzoterem" in van:
        van.add("kezisulyzo")
    elerheto = [g for g in gyakorlatok if g.eszkoz is None or g.eszkoz in van]

    napok = []
    elozo_csoportok = []  # a legutobbi edzesnapon tenylegesen edzett izomcsoportok
    for datum, tipus, jel in het_napjai(kezdo):
        fazis = fazisok[datum]
        if tipus == "edzes":
            nap = edzesnap(datum, jel, fazis, energiak.get(datum), cel_nev, elerheto, kedveltseg, hasznalt)
            hasznalt.update(e["id"] for e in nap["gyakorlatok"])
            elozo_csoportok = list(dict.fromkeys(e["izomcsoport"] for e in nap["gyakorlatok"]))
        elif tipus == "pihenes":
            lista = ", ".join(TARGET_NEV[t] for t in elozo_csoportok)
            reszlet = f" ({lista})" if lista else ""
            nap = {"datum": datum, "tipus": tipus, "fazis": fazis, "gyakorlatok": [], "indoklas": [
                "R1: Pihenőnap a heti ütemezés szerint.",
                f"R9: Tegnap edzettél{reszlet}, ma pihenj, és sétálj egy nagyot.",
            ]}
        else:
            nap = {"datum": datum, "tipus": tipus, "fazis": fazis, "gyakorlatok": [],
                   "indoklas": ["R1: Szabad nap: nincs előírt mozgás."]}
        napok.append(nap)
    return napok