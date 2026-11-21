import csv
from pathlib import Path

from app.models import Gyakorlat

SEED = Path(__file__).parents[1] / "seed" / "gyak_upd.csv"


def gy(id: int, target: str, intenzitas: str, eszkoz: str | None = None, nev: str | None = None) -> Gyakorlat:
    return Gyakorlat(id=id, nev=nev or f"gyak{id}", eszkoz=eszkoz, intenzitas=intenzitas, target=target)


def seed_gyakorlatok() -> list[Gyakorlat]:
    with open(SEED, encoding="utf-8") as f:
        return [
            gy(i, sor["Target"], sor["Intenzitás"], sor["Eszköz"] or None, sor["Név"])
            for i, sor in enumerate(csv.DictReader(f), start=1)
        ]