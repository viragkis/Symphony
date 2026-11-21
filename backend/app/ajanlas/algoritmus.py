from dataclasses import dataclass
from datetime import date, timedelta

from app.ajanlas.szabalyok import EDZESNAP_JELEK, UTEMEZES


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