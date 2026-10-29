from app.schemas.ciklus import CiklusCreate, CiklusPublic, CiklusUpdate
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.deps import CurrentUser, DbSession
from app.models import Ciklus

router = APIRouter(prefix="/api/ciklus", tags=["ciklus"])

@router.post("", response_model=CiklusPublic, status_code=201)
def ciklus_letrehozas(adat: CiklusCreate, felhasznalo: CurrentUser, db: DbSession):
    ciklus = Ciklus(felhasznalo_id=felhasznalo.id, **adat.model_dump())
    db.add(ciklus)
    db.commit()
    db.refresh(ciklus)
    return ciklus


@router.get("", response_model=list[CiklusPublic])
def ciklusok(felhasznalo: CurrentUser, db: DbSession):
    return db.scalars(select(Ciklus).where(Ciklus.felhasznalo_id == felhasznalo.id).order_by(Ciklus.kezdo_datum.desc())).all()


@router.patch("/{ciklus_id}", response_model=CiklusPublic)
def ciklus_modositas(ciklus_id: int, adat: CiklusUpdate, felhasznalo: CurrentUser, db: DbSession):
    ciklus = db.get(Ciklus, ciklus_id)
    if ciklus is None or ciklus.felhasznalo_id != felhasznalo.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Nincs ilyen ciklus")

    valtozasok = adat.model_dump(exclude_unset=True)
    zaro = valtozasok.get("zaro_datum", ciklus.zaro_datum)
    if zaro is not None and zaro < ciklus.kezdo_datum:
        raise HTTPException(422, "A zaro datum nem lehet a kezdo datum elott")
    
    for mezo, ertek in valtozasok.items():
        setattr(ciklus, mezo, ertek)
    
    db.commit()
    db.refresh(ciklus)
    return ciklus