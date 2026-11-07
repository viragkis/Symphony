#ciklus fazis megbecsulese - jelenleg egyszerubb verzio
#alapul veszi a kezdo datumot, korabbi ciklusok hosszat
from dataclasses import dataclass
from datetime import date

from app.models.ciklus import Ciklus
from app.models.konstansok import FAZISOK


@dataclass 
class Szakasz:
    fazis : str
    kezdo_nap : int
    hossz : int

@dataclass
class FazisEredmeny:
    fazis: str
    ciklus_nap: int
    ciklus_hossz: int          # a becsült átlag (kerekítve)
    kovetkezo_fazis: str
    napok_a_kovetkezoig: int
    szakaszok : list[Szakasz]

ALAPERTELMEZETT_VERZES = 5


def verzes_hossz_becsles(korabbiak: list[Ciklus], kezdes: date) -> int:
    #A mostani ciklus saját értéke, különben a korábbiak átlaga, különben 5.
    for ciklus in korabbiak:
        if ciklus.kezdo_datum == kezdes and ciklus.verzes_nap:
            return ciklus.verzes_nap
    korabbi = [c.verzes_nap for c in korabbiak if c.kezdo_datum != kezdes and c.verzes_nap]
    if korabbi:
        return round(sum(korabbi) / len(korabbi))
    return ALAPERTELMEZETT_VERZES

def fazis_becsles(korabbiak : list[Ciklus], kezdes : date, nap : date)-> FazisEredmeny:
    atlag_hossz_lista: list[int] = []
    for eddig in korabbiak:
        if eddig.hossz_nap is None or eddig.kezdo_datum == kezdes or eddig.hossz_nap not in range(21,45): #irrealisztikus adatok igy nem torzitanak
            continue
            
        atlag_hossz_lista.append(eddig.hossz_nap)

    if len(atlag_hossz_lista) == 0:
        atlagos_hossz = 28
    else:
        atlagos_hossz = sum(atlag_hossz_lista)/len(atlag_hossz_lista)
        
    #kutatasok szerint a kovetkezo menzesz kezdete elotti 16-14-edik napig tart az ovulacio
    becsult_ovulacio = round(atlagos_hossz) - 16
    # a vérzés nem érhet az ovuláció kezdetéig, különben eltűnne a follikuláris szakasz
    verzes_hossz = min(verzes_hossz_becsles(korabbiak, kezdes), max(becsult_ovulacio - 2, 1))

    #kiszamoljuk melyik nap vagyunk
    ciklus_nap = (nap - kezdes).days + 1

    fazis = fazis_napra(ciklus_nap, atlagos_hossz, becsult_ovulacio, verzes_hossz)

    #kovetkezo fazis -> tudni kell hány nap van még hátra a ciklusból - abra frontenden
    if fazis == FAZISOK[3]:
    # luteálisból a menstruáció jön, a (hossz + 1). napon
        kovetkezo = FAZISOK[0]
        napok = max(0, round(atlagos_hossz) + 1 - ciklus_nap)
    else:
        elore = ciklus_nap + 1
        while fazis_napra(elore, atlagos_hossz, becsult_ovulacio, verzes_hossz) == fazis:
            elore += 1
        kovetkezo = fazis_napra(elore, atlagos_hossz, becsult_ovulacio, verzes_hossz)
        napok = elore - ciklus_nap

    return FazisEredmeny(
    fazis=fazis,
    ciklus_nap=ciklus_nap,
    ciklus_hossz=round(atlagos_hossz),
    kovetkezo_fazis=kovetkezo,
    napok_a_kovetkezoig=napok,
    szakaszok=fazis_szakaszok(atlagos_hossz, becsult_ovulacio, verzes_hossz))

def fazis_napra(ciklus_nap: int, atlagos_hossz: float, becsult_ovulacio: int, verzes_hossz : int) -> str:
    if ciklus_nap <= 0:
        raise ValueError("kezdes elotti idopont")
    elif ciklus_nap in range(1, verzes_hossz + 1 ):
        fazis = FAZISOK[0] #menstruacios
    elif ciklus_nap in range(verzes_hossz + 1, becsult_ovulacio):
        fazis = FAZISOK[1] #follikularis
    elif ciklus_nap in range(becsult_ovulacio, becsult_ovulacio+3):
        fazis = FAZISOK[2] #ovulacio
    elif ciklus_nap > (atlagos_hossz+7):
        raise ValueError("Lehetseges hogy elfelejtette felvinni a ciklus befejezeset")
    else:
        fazis = FAZISOK[3] #luteális

    return fazis

def fazis_szakaszok(atlagos_hossz: float, becsult_ovulacio: int, verzes_hossz : int) -> list[Szakasz]:
    """A teljes ciklus fázisokra bontva: napról napra végigmegy, és az egymás
    utáni azonos fázisú napokat egy szakaszba fűzi."""
    szakaszok: list[Szakasz] = []
    for nap in range(1, round(atlagos_hossz) + 1):
        fazis = fazis_napra(nap, atlagos_hossz, becsult_ovulacio, verzes_hossz)
        if szakaszok and szakaszok[-1].fazis == fazis:
            szakaszok[-1].hossz += 1
        else:
            szakaszok.append(Szakasz(fazis, nap, 1))
    return szakaszok