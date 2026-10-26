"""Gyakorlatok betoltese CSV-bol.

Tobbszor is futtathato: a mar letezo nevu gyakorlatokat kihagyja.
Futtatas a backend mappabol: python -m seed.seed_gyakorlat
"""

import csv
import pathlib
import sys

from sqlalchemy import func, select

from app.db import SessionLocal
from app.models import Gyakorlat
from app.models.konstansok import INTENZITASOK, TARGETEK

# eleg ezt modositani, ha ujabb adatok jonnek
path_for_csv = pathlib.Path(__file__).parent / "gyak1.csv"

MEZOK = ("nev", "leiras", "eszkoz", "intenzitas", "target")
NEV_MAX_HOSSZ = 100  # a gyakorlat.nev VARCHAR(100)


# beolvasas es ellenorzes
def beolvas():
    #Visszaad egy (tiszta sorok, hibak) part; a hibas sor nem kerul a sorok koze.
    sorok = []
    hibak = []
    latott_nevek = set()

    # utf-8-sig: az Excel BOM-mal mentett UTF-8 fajljat is jol olvassa
    with open(path_for_csv, newline="", encoding="utf-8-sig") as f:
        # elso sor fejlec, tobbibol szotarat ad
        reader = csv.DictReader(f, delimiter=";")

        hianyzo = [m for m in MEZOK if m not in (reader.fieldnames or [])]
        if hianyzo:
            return [], [f"hianyzik a fejlecbol: {', '.join(hianyzo)}"]

        # a fejlec az 1. sor, az elso adatsor a 2.
        for sor_szam, nyers in enumerate(reader, start=2):
            # szokozok levagasa, az ures ertek None (az adatbazisban NULL) lesz
            sor = {mezo: (nyers.get(mezo) or "").strip() or None for mezo in MEZOK}
            hibak_elotte = len(hibak)

            nev = sor["nev"]
            if nev is None:
                hibak.append(f"{sor_szam}. sor: hianyzik a nev")
            else:
                if len(nev) > NEV_MAX_HOSSZ:
                    hibak.append(f"{sor_szam}. sor: a nev tul hosszu ({len(nev)} karakter)")
                if nev.lower() in latott_nevek:
                    hibak.append(f"{sor_szam}. sor: ketszer szerepel a nev: '{nev}'")
                latott_nevek.add(nev.lower())

            if sor["intenzitas"] is None: 
                hibak.append(f"{sor_szam}. sor: hianyzo intenzitas")
            elif sor["intenzitas"] not in INTENZITASOK:
                hibak.append(f"{sor_szam}. sor: ismeretlen intenzitas")

            if sor["target"] is None:
                hibak.append(f"{sor_szam}. sor: hianyzo target")
            elif sor["target"] not in TARGETEK:
                hibak.append(f"{sor_szam}. sor: ismeretlen target")

            if len(hibak) == hibak_elotte:
                sorok.append(sor)

    return sorok, hibak


def feltoltes(sorok):
    #Beirja az uj gyakorlatokat egyetlen tranzakcioban. Visszaad: (uj, kihagyott).
    uj = 0
    kihagyott = 0
    with SessionLocal() as session:
        meglevo = {nev.lower() for nev in session.scalars(select(Gyakorlat.nev))}
        for sor in sorok:
            if sor["nev"].lower() in meglevo:
                kihagyott += 1
                continue
            session.add(Gyakorlat(**sor))
            uj += 1
        session.commit()
    return uj, kihagyott


def osszegzes():
    #Kiirja, hany gyakorlat van target szerint,jelzi az uresen maradtakat.
    with SessionLocal() as session:
        sorok = session.execute(
            select(Gyakorlat.target, func.count()).group_by(Gyakorlat.target)
        ).all()
    darabok = dict(sorok)

    print("Gyakorlatok target szerint:")
    for target in TARGETEK:
        db = darabok.get(target, 0)
        jelzes = " - nincs gyakorlat" if db == 0 else ""
        print(f"  {target:<12} {db}{jelzes}")
    if darabok.get(None):
        print(f"  (target nelkul: {darabok[None]})")


def main():
    if not path_for_csv.exists():
        print(f"Nem talalom a fajlt: {path_for_csv}")
        sys.exit(1)

    sorok, hibak = beolvas()
    if hibak:
        print(f"{len(hibak)} hiba a CSV-ben, semmi nem kerult be az adatbazisba:")
        for hiba in hibak:
            print(f"  {hiba}")
        sys.exit(1)

    uj, kihagyott = feltoltes(sorok)
    print(f"Kesz: {uj} uj gyakorlat, {kihagyott} mar megvolt (kihagyva).")
    osszegzes()


if __name__ == "__main__":
    main()