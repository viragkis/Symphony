import itertools
from datetime import date, timedelta

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.deps import CurrentUser, DbSession
from app.models import Ciklus
from app.shema.ciklus import CiklusCreate, CiklusPublic, CiklusUpdate

router = APIRouter(prefix="/api/ciklus", tags=["ciklus"])

def ciklusok_ujraszamolasa(db: Session, felhasznalo_id: int) -> None:
    """Minden ciklus zaro_datum-a és hossz_nap-ja a következő ciklus kezdetéből adódik.
    Az utolsó (még tartó) ciklushoz nem nyúlunk."""
    ciklusok = db.scalars(select(Ciklus).where(Ciklus.felhasznalo_id == felhasznalo_id).order_by(Ciklus.kezdo_datum)).all()
    for jelenlegi, kovetkezo in itertools.pairwise(ciklusok):
        jelenlegi.zaro_datum = kovetkezo.kezdo_datum - timedelta(days=1)
        jelenlegi.hossz_nap = (kovetkezo.kezdo_datum - jelenlegi.kezdo_datum).days
    if ciklusok:  # az utolsó ciklus még tart
        ciklusok[-1].zaro_datum = None
        ciklusok[-1].hossz_nap = None

@router.post("", response_model=CiklusPublic, status_code=201)
def ciklus_letrehozas(adat: CiklusCreate, felhasznalo: CurrentUser, db: DbSession):
    # ÚJ: ugyanarra a napra ne legyen két ciklus
    letezik = db.scalar(
        select(Ciklus.id).where(
            Ciklus.felhasznalo_id == felhasznalo.id,
            Ciklus.kezdo_datum == adat.kezdo_datum,
        )
    )
    if letezik is not None:
        raise HTTPException(409, "Erre a napra már van rögzített ciklus")
    if adat.kezdo_datum > date.today() + timedelta(days=1):
        raise HTTPException(422, "A kezdő dátum nem lehet a jövőben")

    ciklus = Ciklus(**adat.model_dump(), felhasznalo_id=felhasznalo.id)  # a te sorod marad
    db.add(ciklus)
    ciklusok_ujraszamolasa(db, felhasznalo.id)   # ÚJ: a commit előtt
    db.commit()
    db.refresh(ciklus)
    return ciklus


@router.get("", response_model=list[CiklusPublic])
def ciklusok(felhasznalo: CurrentUser, db: DbSession):
    return db.scalars(select(Ciklus).where(Ciklus.felhasznalo_id == felhasznalo.id).order_by(Ciklus.kezdo_datum.desc())).all()


@router.patch("/ciklus/{ciklus_id}", response_model=CiklusPublic)
def ciklus_modositas(ciklus_id: int, adat: CiklusUpdate, felhasznalo: CurrentUser, db: DbSession):
    ciklus = db.scalar(select(Ciklus).where(Ciklus.id == ciklus_id, Ciklus.felhasznalo_id == felhasznalo.id))
    if ciklus is None:
        raise HTTPException(404, "Nincs ilyen ciklus")

    valtozasok = adat.model_dump(exclude_unset=True)

    uj_kezdet = valtozasok.get("kezdo_datum")
    if uj_kezdet is not None:
        if uj_kezdet > date.today() + timedelta(days=1):
            raise HTTPException(422, "A kezdő dátum nem lehet a jövőben")
        van_mar = db.scalar(
            select(Ciklus.id).where(Ciklus.felhasznalo_id == felhasznalo.id, Ciklus.kezdo_datum == uj_kezdet, Ciklus.id != ciklus.id,))
        if van_mar is not None:
            raise HTTPException(409, "Erre a napra már van rögzített ciklus")

    for mezo, ertek in valtozasok.items():
        setattr(ciklus, mezo, ertek)

    ciklusok_ujraszamolasa(db, felhasznalo.id)
    db.commit()
    db.refresh(ciklus)
    return ciklus

@router.delete("/ciklus/{ciklus_id}", status_code=204)
def ciklus_torles(ciklus_id: int, felhasznalo: CurrentUser, db: DbSession):
    ciklus = db.scalar(select(Ciklus).where(Ciklus.id == ciklus_id, Ciklus.felhasznalo_id == felhasznalo.id))
    if ciklus is None:
        raise HTTPException(404, "Nincs ilyen ciklus")

    db.delete(ciklus)
    db.flush()  # a törlés látszódjon az újraszámoláskor
    ciklusok_ujraszamolasa(db, felhasznalo.id)
    db.commit()