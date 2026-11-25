"""Gyakorlatok betoltese CSV-bol.

Tobbszor is futtathato: a mar letezo nevu gyakorlatokat kihagyja.
Kezeli az ékezetes karaktereket és ellenőrzi az eszközöket.
Futtatas a backend mappabol: python -m seed.seed_gyakorlat
"""

import csv
import pathlib
import sys
import unicodedata

from sqlalchemy import func, select

from app.db import SessionLocal
from app.models import Gyakorlat
from app.models.konstansok import ESZKOZOK, INTENZITASOK, TARGETEK

# eleg ezt modositani, ha ujabb adatok jonnek
path_for_csv = pathlib.Path(__file__).parent / "gyakorlatok_bovitett_v2.csv"

MEZOK = ("nev", "leiras", "eszkoz", "intenzitas", "target")
NEV_MAX_HOSSZ = 100  # a gyakorlat.nev VARCHAR(100)

def fejlec_kulcs(szoveg):
    """Fejléc egységesítése: 'Leírás ' -> 'leiras' (ékezet nélkül, kisbetűvel)."""
    lebontott = unicodedata.normalize("NFD", szoveg)
    return "".join(c for c in lebontott if not unicodedata.combining(c)).strip().lower()

def normalize_text(text):
    """Segédfüggvény szövegek tisztítására és ékezetbarát normalizálására (NFC)."""
    if not text:
        return None
    cleaned = unicodedata.normalize("NFC", str(text)).strip()
    return cleaned if cleaned else None


# beolvasas es ellenorzes
def beolvas():
    """Visszaad egy (tiszta sorok, hibak) párt; a hibás sor nem kerül a sorok közé."""
    sorok = []
    hibak = []
    latott_nevek = set()

    # utf-8-sig: az Excel BOM-mal mentett UTF-8 fájlját is jól olvassa
    with open(path_for_csv, newline="", encoding="utf-8-sig") as f:
        # első sor fejléc, többiből szótárat ad
        reader = csv.DictReader(f, delimiter=",")
        # a fejléc 'Név', 'Leírás' stb.: egységesítjük a kulcsokat (ékezet nélkül, kisbetűvel)
        reader.fieldnames = [fejlec_kulcs(n) for n in (reader.fieldnames or [])]

        hianyzo = [m for m in MEZOK if m not in (reader.fieldnames or [])]

        hianyzo = [m for m in MEZOK if m not in (reader.fieldnames or [])]
        if hianyzo:
            return [], [f"hiányzik a fejlécből: {', '.join(hianyzo)}"]

        # a fejléc az 1. sor, az első adatsor a 2.
        for sor_szam, nyers in enumerate(reader, start=2):
            # Minden mező normalizálása (ékezetek és üres értékek kezelése)
            sor = {mezo: normalize_text(nyers.get(mezo)) for mezo in MEZOK}
            hibak_elotte = len(hibak)

            nev = sor["nev"]
            if nev is None:
                hibak.append(f"{sor_szam}. sor: hiányzik a név")
            else:
                if len(nev) > NEV_MAX_HOSSZ:
                    hibak.append(f"{sor_szam}. sor: a név túl hosszú ({len(nev)} karakter)")
                
                # Duplikáció szűrés ékezet- és kisbetűérzékeny módon
                nev_kulcs = nev.lower()
                if nev_kulcs in latott_nevek:
                    hibak.append(f"{sor_szam}. sor: kétszer szerepel a név: '{nev}'")
                latott_nevek.add(nev_kulcs)

            # Eszköz ellenőrzése (ha van megadva, szerepelnie kell az ESZKOZOK-ban)
            eszkoz = sor["eszkoz"]
            if eszkoz is not None and eszkoz not in ESZKOZOK:
                hibak.append(f"{sor_szam}. sor: ismeretlen eszköz ('{eszkoz}')")

            if sor["intenzitas"] is None: 
                hibak.append(f"{sor_szam}. sor: hiányzó intenzitás")
            elif sor["intenzitas"] not in INTENZITASOK:
                hibak.append(f"{sor_szam}. sor: ismeretlen intenzitás")

            if sor["target"] is None:
                hibak.append(f"{sor_szam}. sor: hiányzó target")
            elif sor["target"] not in TARGETEK:
                hibak.append(f"{sor_szam}. sor: ismeretlen target")

            if len(hibak) == hibak_elotte:
                sorok.append(sor)

    return sorok, hibak


def feltoltes(sorok):
    """Beírja az új gyakorlatokat egyetlen tranzakcióban. Visszaad: (új, kihagyott)."""
    uj = 0
    kihagyott = 0
    with SessionLocal() as session:
        # Meglévő nevek betöltése és normalizálása az adatbázisból
        meglevo = {
            unicodedata.normalize("NFC", nev).lower() 
            for nev in session.scalars(select(Gyakorlat.nev)) 
            if nev is not None
        }
        
        for sor in sorok:
            nev = sor["nev"]
            nev_kulcs = nev.lower()
            
            if nev_kulcs in meglevo:
                kihagyott += 1
                continue
                
            session.add(Gyakorlat(**sor))
            meglevo.add(nev_kulcs)
            uj += 1
            
        session.commit()
    return uj, kihagyott


def osszegzes():
    """Kiírja, hány gyakorlat van target szerint, jelzi az üresen maradottakat."""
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
        print(f"  (target nélkül: {darabok[None]})")


def main():
    if not path_for_csv.exists():
        print(f"Nem találom a fájlt: {path_for_csv}")
        sys.exit(1)

    sorok, hibak = beolvas()
    if hibak:
        print(f"{len(hibak)} hiba a CSV-ben, semmi nem került be az adatbázisba:")
        for hiba in hibak:
            print(f"  {hiba}")
        sys.exit(1)

    uj, kihagyott = feltoltes(sorok)
    print(f"Kész: {uj} új gyakorlat, {kihagyott} már megvolt (kihagyva).")
    osszegzes()


if __name__ == "__main__":
    main()