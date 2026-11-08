#A celok betoltese.

#Tobbszor is futtathato: a mar letezo celokat kihagyja. Futtatas a backend mappabol: python -m seed.seed_cel

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Cel
from app.models.konstansok import CELOK


def main():
    with SessionLocal() as session:
        meglevo = set(session.scalars(select(Cel.nev)))
        uj = [Cel(nev=nev) for nev in CELOK if nev not in meglevo]
        session.add_all(uj)
        session.commit()
    print(f"Kesz: {len(uj)} uj cel, {len(CELOK) - len(uj)} mar megvolt (kihagyva).")


if __name__ == "__main__":
    main()