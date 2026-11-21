# az uj ajanlo tiszta logikaja: nincs adatbazis, sima ertekekkel tesztelheto
# a gyakorlatok olyan objektumok, amiknek van id, nev, eszkoz, intenzitas es target attributuma
from collections.abc import Callable
from dataclasses import dataclass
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
from app.ajanlas.tipusok import Edzesnap, Ok, TervElem
from app.models.konstansok import INTENZITASOK



#R1
@dataclass(frozen=True)
class NapKeret:
    datum: date
    tipus: str  # NAP_TIPUSOK valamelyike
    jel: str | None  # edzesnapon A / B / C, egyebkent None


def het_napjai(kezdo: date) -> list[NapKeret]:
    #R1: a kezdo naptol szamolt 7 nap, a napok tipusaval es az edzesnapok jelevel.
    jelek = iter(EDZESNAP_JELEK)
    napok = []
    for i, tipus in enumerate(UTEMEZES):
        jel = next(jelek) if tipus == "edzes" else None
        napok.append(NapKeret(kezdo + timedelta(days=i), tipus, jel))
    return napok


#R2, R8 intenzitas

def _nevek(intenzitasok: tuple[str, ...], elvalaszto: str = ", ") -> str:
    return elvalaszto.join(INTENZITAS_NEV[i] for i in intenzitasok)


def _egy_fokkal_lejjebb(intenzitasok: tuple[str, ...]) -> tuple[str, ...]:
    """Minden intenzitas egy szinttel alacsonyabb (az 'alacsony' alatt nincs tovabb); a sorrend marad."""
    uj: list[str] = []
    for intenzitas in intenzitasok:
        lejjebb = INTENZITASOK[max(INTENZITASOK.index(intenzitas) - 1, 0)]
        if lejjebb not in uj:
            uj.append(lejjebb)
    return tuple(uj)


def engedett_intenzitas(fazis: str, energia: int | None) -> tuple[tuple[str, ...], list[Ok]]:
    #R2 + R8: a fazis szerinti intenzitasok (az elso elonyben, a masodik masodlagos),alacsony napi energiaszintnel egy fokkal lejjebb.Visszaadja az indoklasokat is."
    intenzitasok = FAZIS_INTENZITAS[fazis]
    nev = FAZIS_NEV[fazis].capitalize()
    if len(intenzitasok) == 1:
        szoveg = f"{nev} fázis: csak {_nevek(intenzitasok)} intenzitású gyakorlatok engedettek."
    else:
        elonyben, masodlagos = intenzitasok
        szoveg = (
            f"{nev} fázis: előnyben {INTENZITAS_NEV[elonyben]}, "
            f"másodlagosan {INTENZITAS_NEV[masodlagos]} intenzitású gyakorlatok."
        )
    okok = [Ok("R2", ",".join(intenzitasok), szoveg)]

    if energia is not None and energia <= ENERGIA_ALACSONY:
        lejjebb = _egy_fokkal_lejjebb(intenzitasok)
        if lejjebb != intenzitasok:  # ha mar a legalacsonyabb szinten vagyunk, nincs mit mondani
            okok.append(
                Ok(
                    "R8",
                    str(energia),
                    f"Alacsony napi energiaszint ({energia}/5) miatt az intenzitás egy fokkal csökkent: "
                    f"{_nevek(lejjebb)}.",
                )
            )
            intenzitasok = lejjebb
    return intenzitasok, okok


#R4 eszkoz
def eszkozok_listaja(szoveg: str | None) -> list[str]:
    return [e.strip() for e in (szoveg or "").split(",") if e.strip()]


def elerheto_gyakorlatok(osszes: list, eszkozok: list[str]) -> list:
    #R4: az eszkoz nelkuli (sajat testsuly) es a felhasznalo eszkozeivel vegezheto gyakorlatok. Az edzoteremben kezisulyzo is van.
    van = set(eszkozok)
    if "edzoterem" in van:
        van.add("kezisulyzo")
    return [g for g in osszes if g.eszkoz is None or g.eszkoz in van]


#R6 pontozas
def pontszam(gyakorlat, intenzitasok: tuple[str, ...], kedveltseg: dict[int, int], hasznalt: set[int]) -> tuple[int, Ok]:
    #R6: pont = intenzitas-illeszkedes (0..2) + kedveltseg (-3..3) - ismetles (1, ha mar szerepelt).
    if gyakorlat.intenzitas in intenzitasok:
        illeszkedes = PONTOK[intenzitasok.index(gyakorlat.intenzitas)]
    else:
        illeszkedes = 0
    kedv = max(-KEDVELTSEG_HATAR, min(KEDVELTSEG_HATAR, kedveltseg.get(gyakorlat.id, 0)))
    ismetles = -ISMETLES_BUNTETES if gyakorlat.id in hasznalt else 0
    pont = illeszkedes + kedv + ismetles
    szoveg = (
        f"{gyakorlat.nev}: {pont} pont (intenzitás-illeszkedés {illeszkedes:+d}, "
        f"kedveltség {kedv:+d}, ismétlés {ismetles:+d})."
    )
    return pont, Ok("R6", str(pont), szoveg)


#R5,R10 izomcsoport
def tartalek_intenzitasok(intenzitasok: tuple[str, ...]) -> list[str]:
    #R5: az engedettnel alacsonyabb szintek (a kozelebbi elol), utana a magasabbak (a kozelebbi elol)."""
    indexek = sorted(INTENZITASOK.index(i) for i in intenzitasok)
    alacsonyabb = [INTENZITASOK[i] for i in range(indexek[0] - 1, -1, -1)]
    magasabb = [INTENZITASOK[i] for i in range(indexek[-1] + 1, len(INTENZITASOK))]
    return alacsonyabb + magasabb


def csoport_valasztas(elerheto: list, target: str, intenzitasok: tuple[str, ...], kedveltseg: dict[int, int], hasznalt: set[int]) -> tuple[list[tuple], list[Ok]]:
    #Egy izomcsoport gyakorlatai: pont szerint csokkenoen, egyenlo pontnal id szerint.Visszaadja a (gyakorlat, R6-indoklas) parokat es a csoport szintu indoklasokat (R5, R10)."""
    nev = TARGET_NEV[target].capitalize()
    sajat = [g for g in elerheto if g.target == target]
    jeloltek = [g for g in sajat if g.intenzitas in intenzitasok]
    okok: list[Ok] = []

    if not jeloltek:
        for tartalek in tartalek_intenzitasok(intenzitasok):
            jeloltek = [g for g in sajat if g.intenzitas == tartalek]
            if jeloltek:
                okok.append(Ok(
                    "R5", tartalek,
                    f"{nev}: nincs {_nevek(intenzitasok, ' vagy ')} intenzitású gyakorlat, "
                    f"ezért a legközelebbi elérhető szint jött: {INTENZITAS_NEV[tartalek]}.",
                ))
                break

    if not jeloltek:
        okok.append(Ok("R10", target, f"{nev}: nincs elérhető gyakorlat, ezért ez az izomcsoport kimarad."))
        return [], okok

    pontozott = [(g, *pontszam(g, intenzitasok, kedveltseg, hasznalt)) for g in jeloltek]
    pontozott.sort(key=lambda x: (-x[1], x[0].id))
    return [(g, ok) for g, _, ok in pontozott[:GYAKORLAT_TARGETENKENT]], okok


# R7 cel
def cel_parameterek(cel_nev: str | None) -> tuple[dict, Ok]:
    if cel_nev in CEL_PARAMETEREK:
        kulcs, elo = cel_nev, f"Cél: {CEL_NEV[cel_nev]}"
    else:
        kulcs, elo = ALAP_CEL, "Nincs kiválasztott cél, általános paraméterek"
    p = CEL_PARAMETEREK[kulcs]
    return p, Ok("R7", kulcs, f"{elo}: {p['sorozat']} sorozat × {p['ismetles']} ismétlés, {p['pihenoido_mp']} mp pihenő.")


# edzesnap, pihenonap, szabad nap 
def edzesnap_osszeallit(nap: NapKeret, fazis: str, energia: int | None, cel_nev: str | None,
                        elerheto: list, kedveltseg: dict[int, int], hasznalt: set[int]) -> Edzesnap:
    intenzitasok, okok = engedett_intenzitas(fazis, energia)
    csoportok = NAP_FELOSZTAS[nap.jel]
    parameterek, cel_ok = cel_parameterek(cel_nev)
    okok = [
        Ok("R1", "edzes", f"Edzésnap ({nap.jel}) a heti ütemezés szerint."),
        *okok,
        Ok("R3", nap.jel, f"{nap.jel}-nap izomcsoportjai: {', '.join(TARGET_NEV[t] for t in csoportok)}."),
        cel_ok,
    ]

    elemek: list[TervElem] = []
    kivalasztott = set(hasznalt)
    for target in csoportok:
        talalatok, csoport_okok = csoport_valasztas(elerheto, target, intenzitasok, kedveltseg, kivalasztott)
        okok.extend(csoport_okok)
        for gyakorlat, ok in talalatok:
            elemek.append(TervElem(gyakorlat.id, parameterek["sorozat"], parameterek["ismetles"],
                                   parameterek["pihenoido_mp"], [ok]))
            kivalasztott.add(gyakorlat.id)
    return Edzesnap(nap.datum, "edzes", fazis, elemek, okok)


def pihenonap_uzenet(elozo_csoportok: list[str]) -> Ok:
    #R9: szoveges javaslat az elozo edzesnap utan.
    if elozo_csoportok:
        lista = ", ".join(TARGET_NEV[t] for t in elozo_csoportok)
        szoveg = f"Tegnap edzettél ({lista}), ma pihenj, és sétálj egy nagyot."
    else:
        szoveg = "Tegnap edzésnap volt, ma pihenj, és sétálj egy nagyot."
    return Ok("R9", ",".join(elozo_csoportok), szoveg)


# heti terv 

def heti_terv(kezdo: date, fazis_fuggveny: Callable[[date], str], gyakorlatok: list, eszkozok: list[str],
              cel_nev: str | None = None, kedveltseg: dict[int, int] | None = None,
              elozo_het: set[int] | None = None, energiak: dict[date, int] | None = None) -> list[Edzesnap]:
    #A teljes het terve. A fazist fuggvenyen keresztul kapja, igy az adatbazistol fuggetlen.Ha a fazisbecsles hibat dob (pl. tul hosszu ciklus), az felfele terjed.
    kedveltseg = kedveltseg or {}
    energiak = energiak or {}
    hasznalt = set(elozo_het or ())  # az elozo heti es a heten mar kivalasztott gyakorlatok
    elerheto = elerheto_gyakorlatok(gyakorlatok, eszkozok)
    target_szerint = {g.id: g.target for g in elerheto}

    napok: list[Edzesnap] = []
    elozo_csoportok: list[str] = []
    for keret in het_napjai(kezdo):
        fazis = fazis_fuggveny(keret.datum)
        if keret.tipus == "edzes":
            nap = edzesnap_osszeallit(keret, fazis, energiak.get(keret.datum), cel_nev, elerheto, kedveltseg, hasznalt)
            hasznalt.update(e.gyakorlat_id for e in nap.elemek)
            elozo_csoportok = list(dict.fromkeys(target_szerint[e.gyakorlat_id] for e in nap.elemek))
        elif keret.tipus == "pihenes":
            nap = Edzesnap(keret.datum, "pihenes", fazis, [], [
                Ok("R1", "pihenes", "Pihenőnap a heti ütemezés szerint."),
                pihenonap_uzenet(elozo_csoportok),
            ])
        else:
            nap = Edzesnap(keret.datum, "szabad", fazis, [], [
                Ok("R1", "szabad", "Szabad nap: nincs előírt mozgás."),
            ])
        napok.append(nap)
    return napok