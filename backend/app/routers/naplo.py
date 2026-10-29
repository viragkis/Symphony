from datetime import date

from app.shema.napi_bejegyzes import (
    NapiBejegyzesCreate,
    NapiBejegyzesPublic,
    NapiBejegyzesUpdate,
)
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.deps import CurrentUser, DbSession
from app.models import NapiBejegyzes

router = APIRouter(prefix="/api/naplo", tags=["naplo"])


@router.post("", response_model=NapiBejegyzesPublic, status_code=201)
def bejegyzes_letrehozas(adat : NapiBejegyzesCreate, felhasznalo : CurrentUser, db : DbSession):
    #csak egyszer hozhat letre, ha van akkor majd csak szerkesztheti
    marvan = db.scalar(select(NapiBejegyzes).where(NapiBejegyzes.felhasznalo_id==felhasznalo.id, NapiBejegyzes.datum==adat.datum))

    if marvan:
        raise HTTPException(status.HTTP_409_CONFLICT, "erre a napra mar van bejegyzes")

    bejegyzes = NapiBejegyzes(felhasznalo_id=felhasznalo.id, **adat.model_dump())
    
    db.add(bejegyzes)
    db.commit()
    db.refresh(bejegyzes)
    return bejegyzes

@router.get("", response_model=list[NapiBejegyzesPublic])
def bejegyzesek_listazasa(felhasznalo : CurrentUser, db : DbSession, tol:date|None=None, ig:date|None=None):
    lekerdezes = select(NapiBejegyzes).where(NapiBejegyzes.felhasznalo_id==felhasznalo.id)

    if tol is not None:
        lekerdezes = lekerdezes.where(NapiBejegyzes.datum >= tol)
    if ig is not None:
        lekerdezes = lekerdezes.where(NapiBejegyzes.datum<=ig)

    return db.scalars(lekerdezes.order_by(NapiBejegyzes.datum.desc())).all()

#ha modositani akarod akkor kilistazod, es az megmondja az id-t -> datumnal tobb a hibazasi lehetoseg
@router.patch("/{bejegyzes_id}", response_model=NapiBejegyzesPublic)
def bejegyzes_szerkesztes(bejegyzes_id : int, adat : NapiBejegyzesUpdate, felhasznalo : CurrentUser, db : DbSession):
    bejegyzes = db.get(NapiBejegyzes, bejegyzes_id)

    if bejegyzes is None or bejegyzes.felhasznalo_id != felhasznalo.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Nincs ilyen bejegyzes")
    
    for mezo, ertek in adat.model_dump(exclude_unset=True).items():
        setattr(bejegyzes, mezo, ertek)
    
    db.commit()
    db.refresh(bejegyzes)
    return bejegyzes