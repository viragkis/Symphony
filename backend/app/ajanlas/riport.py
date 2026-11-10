from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta

from app.ajanlas.fazis import fazis_becsles
from app.models import Ciklus, NapiBejegyzes


@dataclass
class Het:
    sorszam: int
    kezdet: date
    atlag_energia: float | None
    fazis: str | None
    bejegyzesek: int


def nap_fazisa(ciklusok: list[Ciklus], nap: date) -> str | None:
    #Melyik fázisban volt a felhasználó az adott napon? None, ha nem tudjuk(még nem volt ciklus, vagy a ciklus már túl hosszú volt).
    korabbiak = sorted(
        (c for c in ciklusok if c.kezdo_datum <= nap),
        key=lambda c: c.kezdo_datum,
        reverse=True,
    )
    if not korabbiak:
        return None
    try:
        return fazis_becsles(korabbiak, korabbiak[0].kezdo_datum, nap).fazis
    except ValueError:
        return None


def heti_energia(bejegyzesek: list[NapiBejegyzes], ciklusok: list[Ciklus], ig: date, hetek: int = 7) -> list[Het]:
    #A `hetek` darab 7 napos szakasz, az utolsó az `ig` napon ér véget. Hetenként: az energiaszint átlaga és a leggyakoribb fázis.
    elso_nap = ig - timedelta(days=hetek * 7 - 1)
    eredmeny: list[Het] = []
    for i in range(hetek):
        het_kezdet = elso_nap + timedelta(days=7 * i)
        napok = [het_kezdet + timedelta(days=d) for d in range(7)]


        #energiaszint, bejegyszesenkent, ha az energiaszint nem nulla, es a datum a ket keret koze esik
        energiak = [
            b.energiaszint
            for b in bejegyzesek
            if b.energiaszint is not None and napok[0] <= b.datum <= napok[-1]
        ]
        fazisok = [f for f in (nap_fazisa(ciklusok, n) for n in napok) if f is not None]

        eredmeny.append(
            Het(
                sorszam=i + 1,
                kezdet=het_kezdet,
                atlag_energia=round(sum(energiak) / len(energiak), 2) if energiak else None,
                fazis=Counter(fazisok).most_common(1)[0][0] if fazisok else None,
                bejegyzesek=len(energiak),
            )
        )
    return eredmeny


def leggyakoribb_tunetek(bejegyzesek: list[NapiBejegyzes], db: int = 5) -> list[tuple[str, int]]:
    szamlalo: Counter[str] = Counter()
    for b in bejegyzesek:
        if not b.tunetek:
            continue
        for tunet in b.tunetek.split(","):
            tunet = tunet.strip()
            if tunet:
                szamlalo[tunet] += 1
    return szamlalo.most_common(db)

def terv_kovetes(generalt: int, elvegzett: int) -> dict:
    #a tervbe kerult gyakorlatok hany szazalekat pipalta ki a felhasznalo
    szazalek = round(100 * elvegzett / generalt) if generalt else None
    return {"generalt": generalt, "elvegzett": elvegzett, "szazalek": szazalek}

def atlag_ciklushossz(ciklusok: list[Ciklus]) -> float | None:
    #A lezárt ciklusok átlagos hossza (az irreális értékeket kihagyja).
    hosszak = [c.hossz_nap for c in ciklusok if c.hossz_nap is not None and 21 <= c.hossz_nap <= 44]
    return round(sum(hosszak) / len(hosszak), 1) if hosszak else None