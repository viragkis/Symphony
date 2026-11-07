from dataclasses import asdict
from datetime import date

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.ajanlas.fazis import fazis_becsles
from app.deps import CurrentUser, DbSession
from app.models import Ciklus, FazisBecsles
from app.shema.napi_bejegyzes import FazisBecslesPublic, FazisReszletek

router = APIRouter(prefix="/api", tags=["ajanlo"])


@router.get("/fazis", response_model=FazisReszletek)
def fazis_lekerdezes(felhasznalo: CurrentUser, db: DbSession, datum: date | None = None):
    if datum is None:
        datum = date.today()

    # a datumig kezdodott ciklusok, a legfrissebb elol    
    ciklusok = db.scalars(select(Ciklus).where(Ciklus.felhasznalo_id==felhasznalo.id, Ciklus.kezdo_datum<=datum).order_by(Ciklus.kezdo_datum.desc())).all()

    if not ciklusok:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "nincs rogzitett ciklus erre a napra")
    
    try:
        eredmeny = fazis_becsles(ciklusok, ciklusok[0].kezdo_datum, datum)
    except ValueError as hiba:
        raise HTTPException(422, str(hiba))

    # felhasznalonkent es naponkent egy sor van: van mar -> frissit, nincs -> uj
    becsles = db.scalar(select(FazisBecsles).where(FazisBecsles.felhasznalo_id == felhasznalo.id, FazisBecsles.datum == datum))
    if becsles is None:
        becsles = FazisBecsles(felhasznalo_id = felhasznalo.id, datum=datum, fazis=eredmeny.fazis)
        db.add(becsles)
    else:
        becsles.fazis = eredmeny.fazis
    db.commit()
    db.refresh(becsles)

    alap = FazisBecslesPublic.model_validate(becsles).model_dump()
    return FazisReszletek(
        **alap,
        ciklus_nap= eredmeny.ciklus_nap,
        ciklus_hossz=eredmeny.ciklus_hossz,
        kovetkezo_fazis = eredmeny.kovetkezo_fazis,
        napok_a_kovetkezoig=eredmeny.napok_a_kovetkezoig,
        szakaszok=[asdict(sz) for sz in eredmeny.szakaszok],
    )