import itertools
from datetime import timedelta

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
    for jelenlegi, kovetkezo in itertools.pairwise(ciklusok, ciklusok[1:]):
        jelenlegi.zaro_datum = kovetkezo.kezdo_datum - timedelta(days=1)
        jelenlegi.hossz_nap = (kovetkezo.kezdo_datum - jelenlegi.kezdo_datum).days

@router.post("/ciklus", response_model=CiklusPublic, status_code=201)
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

    ciklus = Ciklus(**adat.model_dump(), felhasznalo_id=felhasznalo.id)  # a te sorod marad
    db.add(ciklus)
    ciklusok_ujraszamolasa(db, felhasznalo.id)   # ÚJ: a commit előtt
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