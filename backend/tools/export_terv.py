#Egy het edzesterve JSON-ba es Markdownba, az alkalmazas, az adatbazis es a bejelentkezes nelkul -- dokumentacio egyszerubb

#Futtatas a backend mappabol:
#python -m tools.export_terv --ciklus-kezdet 2026-11-10 --kezdo 2026-11-23 --cel fogyas --eszkozok kezisulyzo,gumi_szalag


#python -m tools.export_terv --ciklus-kezdet 2026-11-18 --ciklus-hossz 28 --verzes-nap 5 --kezdo 2026-11-22 --cel altalanos --eszkozok ugrokotel --kimenet A_het1.json
#python -m tools.export_terv --ciklus-kezdet 2026-11-18 --ciklus-hossz 28 --verzes-nap 5 --kezdo 2026-11-22 --cel tomegnoveles --eszkozok gumi_szalag --kimenet B_het1.json

#Kimenet: terv.json es terv.md (a --kimenet kapcsoloval masik helyre is irhato).

import argparse
import csv
import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

from app.ajanlas.algoritmus import heti_terv
from app.ajanlas.fazis import fazis_becsles
from app.ajanlas.szabalyok import FAZIS_NEV, INTENZITAS_NEV, TARGET_NEV
from app.models import Ciklus, Gyakorlat
from app.models.konstansok import CELOK

SEED = Path(__file__).parents[1] / "seed" / "gyakorlatok_bovitett_v2.csv"
#SEED = Path(__file__).parents[1] / "seed" / "gyakorlatok_teszthez_alacsony_vall_nelkul.csv"
HETNAPOK = ["hétfő", "kedd", "szerda", "csütörtök", "péntek", "szombat", "vasárnap"]
NAPTIPUS_NEV = {"edzes": "edzésnap", "pihenes": "pihenőnap", "szabad": "szabad nap"}


def betolt_gyakorlatok() -> list[Gyakorlat]:
    # a gyakorlatok a CSV sorrendje szerint kapnak azonositot (1-tol), mint a seedelt adatbazisban
    with open(SEED, encoding="utf-8") as f:
        return [Gyakorlat(id=i, nev=s["Név"], eszkoz=s["Eszköz"] or None, intenzitas=s["Intenzitás"], target=s["Target"])
                for i, s in enumerate(csv.DictReader(f), start=1)]


def kod_verzio() -> str | None:
    try:
        mappa = Path(__file__).parent
        rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True, cwd=mappa).stdout.strip()
        valtozott = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, check=True, cwd=mappa).stdout.strip()
        return rev + ("-dirty" if valtozott else "")
    except (OSError, subprocess.CalledProcessError):
        return None


def fazis_es_ciklusnap(nap: date, ciklus_kezdet: date, hossz: int, verzes_nap: int) -> tuple[str, int]:
    # a ciklus vegen a kovetkezo, azonos hosszu ciklus kezdodik (feltetelezes)
    if nap < ciklus_kezdet:
        raise ValueError("a datum a ciklus kezdete elott van")
    kezdes = ciklus_kezdet + timedelta(days=(nap - ciklus_kezdet).days // hossz * hossz)
    korabbiak = []
    for i in range(3):
        korabbiak.append(Ciklus(kezdo_datum=kezdes - timedelta(days=hossz * (i + 1)), hossz_nap=hossz, verzes_nap=verzes_nap))
    eredmeny = fazis_becsles(korabbiak, kezdes, nap)
    return eredmeny.fazis, eredmeny.ciklus_nap


def terv_keszit(kezdo: date, ciklus_kezdet: date, hossz: int, verzes_nap: int, cel: str | None,
                eszkozok: list[str], energiak: dict[date, int]) -> dict:
    fazisok, ciklus_napok = {}, {}
    for i in range(7):
        nap = kezdo + timedelta(days=i)
        fazisok[nap], ciklus_napok[nap] = fazis_es_ciklusnap(nap, ciklus_kezdet, hossz, verzes_nap)
    het = heti_terv(kezdo, fazisok, betolt_gyakorlatok(), eszkozok, cel_nev=cel, energiak=energiak)
    napok = [{**nap, "datum": nap["datum"].isoformat(), "ciklus_nap": ciklus_napok[nap["datum"]]} for nap in het]
    return {
        "bemenet": {"kezdo": kezdo.isoformat(), "ciklus_kezdet": ciklus_kezdet.isoformat(), "ciklus_hossz": hossz,
                    "verzes_nap": verzes_nap, "cel": cel, "eszkozok": eszkozok,
                    "energia": {d.isoformat(): e for d, e in energiak.items()}},
        "kod_verzio": kod_verzio(),
        "napok": napok,
    }


def markdown(terv: dict) -> str:
    sorok = ["# Heti edzésterv", ""]
    for nap in terv["napok"]:
        datum = date.fromisoformat(nap["datum"])
        sorok += [f"## {nap['datum']}, {HETNAPOK[datum.weekday()]} – {NAPTIPUS_NEV[nap['tipus']]} "
                  f"({FAZIS_NEV[nap['fazis']]} fázis, {nap['ciklus_nap']}. ciklusnap)", ""]
        if nap["gyakorlatok"]:
            sorok += ["| Gyakorlat | Izomcsoport | Intenzitás | Sorozat × ismétlés | Pihenő |", "|---|---|---|---|---|"]
            for e in nap["gyakorlatok"]:
                sorok.append(f"| {e['nev']} | {TARGET_NEV[e['izomcsoport']]} | {INTENZITAS_NEV[e['intenzitas']]} | "
                             f"{e['sorozat']} × {e['ismetles']} | {e['pihenoido_mp']} mp |")
            sorok.append("")
        sorok += ["Indoklás:"] + [f"- {szoveg}" for szoveg in nap["indoklas"]]
        sorok += [f"- {e['indoklas']}" for e in nap["gyakorlatok"]] + [""]
    return "\n".join(sorok)


def energia_szotar(szoveg: str) -> dict[date, int]:
    # '2026-11-25=2,2026-11-27=1'
    if not szoveg:
        return {}
    return {date.fromisoformat(d): int(e) for d, e in (par.split("=") for par in szoveg.split(","))}


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ciklus-kezdet", type=date.fromisoformat, required=True, help="a jelenlegi ciklus elso napja")
    p.add_argument("--kezdo", type=date.fromisoformat, default=date.today(), help="a het elso napja (alapertek: ma)")
    p.add_argument("--ciklus-hossz", type=int, default=28)
    p.add_argument("--verzes-nap", type=int, default=5)
    p.add_argument("--cel", choices=CELOK)
    p.add_argument("--eszkozok", default="", help="pl. kezisulyzo,gumi_szalag")
    p.add_argument("--energia", default="", help="napi energiaszint 1-5: datum=ertek,datum=ertek")
    p.add_argument("--kimenet", type=Path, default=Path("terv.json"))
    a = p.parse_args(argv)

    terv = terv_keszit(a.kezdo, a.ciklus_kezdet, a.ciklus_hossz, a.verzes_nap, a.cel,
                       [e for e in a.eszkozok.split(",") if e], energia_szotar(a.energia))
    a.kimenet.write_text(json.dumps(terv, ensure_ascii=False, indent=2), encoding="utf-8")
    md = a.kimenet.with_suffix(".md")
    md.write_text(markdown(terv), encoding="utf-8")
    print(f"{a.kimenet} és {md} kész")


if __name__ == "__main__":
    main()