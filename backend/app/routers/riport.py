from dataclasses import asdict
from datetime import date, timedelta

from fastapi import APIRouter
from sqlalchemy import select

from app.ajanlas.riport import atlag_ciklushossz, heti_energia, leggyakoribb_tunetek
from app.deps import CurrentUser, DbSession
from app.models import Ciklus, NapiBejegyzes
from app.shema.riport import RiportPublic

router = APIRouter(prefix="/api", tags=["riport"])

HETEK = 7  # ennyi hetet mutat a diagram
TUNET_NAPOK = 30  # a leggyakoribb tuneteket az utolso 30 napbol szamoljuk


@router.get("/riport", response_model=RiportPublic)
def riport(felhasznalo: CurrentUser, db: DbSession, ig: date | None = None):
    if ig is None:
        ig = date.today()
    tol = ig - timedelta(days=HETEK * 7 - 1)

    ciklusok = db.scalars(select(Ciklus).where(Ciklus.felhasznalo_id == felhasznalo.id).order_by(Ciklus.kezdo_datum)).all()
    bejegyzesek = db.scalars(select(NapiBejegyzes).where(NapiBejegyzes.felhasznalo_id == felhasznalo.id, NapiBejegyzes.datum >= tol,NapiBejegyzes.datum <= ig,)).all()

    tunet_tol = ig - timedelta(days=TUNET_NAPOK - 1)
    havi_bejegyzesek = [b for b in bejegyzesek if b.datum >= tunet_tol]

    return RiportPublic(
        tol=tol,
        ig=ig,
        hetek=[asdict(het) for het in heti_energia(bejegyzesek, ciklusok, ig, HETEK)],
        atlag_ciklushossz=atlag_ciklushossz(ciklusok),
        ciklusok_szama=len(ciklusok),
        tunetek=[{"nev": nev, "db": db_} for nev, db_ in leggyakoribb_tunetek(havi_bejegyzesek)],
    )