from dataclasses import dataclass
from datetime import date, timedelta

from app.ajanlas.szabalyok import (
    ENERGIA_ALACSONY,
    EDZESNAP_JELEK,
    FAZIS_INTENZITAS,
    FAZIS_NEV,
    INTENZITAS_NEV,
    UTEMEZES,
)
from app.ajanlas.tipusok import Ok
from app.models.konstansok import INTENZITASOK


@dataclass(frozen=True)
class NapKeret:
    datum: date
    tipus: str       # NAP_TIPUSOK valamelyike
    jel: str | None  # edzesnapon A / B / C, egyebkent None


def het_napjai(kezdo: date) -> list[NapKeret]:
    #R1: a kezdo naptol szamolt 7 nap, a napok tipusaval es az edzesnapok jelevel.
    jelek = iter(EDZESNAP_JELEK)
    napok = []
    for i, tipus in enumerate(UTEMEZES):
        jel = next(jelek) if tipus == "edzes" else None
        napok.append(NapKeret(kezdo + timedelta(days=i), tipus, jel))
    return napok

def _nevek(intenzitasok: tuple[str, ...]) -> str:
    return ", ".join(INTENZITAS_NEV[i] for i in intenzitasok)


def _egy_fokkal_lejjebb(intenzitasok: tuple[str, ...]) -> tuple[str, ...]:
    #Minden intenzitas egy szinttel alacsonyabb (az 'alacsony' alatt nincs tovabb); a sorrend marad
    uj: list[str] = []
    for intenzitas in intenzitasok:
        lejjebb = INTENZITASOK[max(INTENZITASOK.index(intenzitas) - 1, 0)]
        if lejjebb not in uj:
            uj.append(lejjebb)
    return tuple(uj)


def engedett_intenzitas(fazis: str, energia: int | None) -> tuple[tuple[str, ...], list[Ok]]:
    #R2 + R8: a fazis szerinti intenzitasok (az elso elonyben, a masodik masodlagos),alacsony napi energiaszintnel egy fokkal lejjebb. Visszaadja az indoklasokat is."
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