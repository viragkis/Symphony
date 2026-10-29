from fastapi import APIRouter
from sqlalchemy import select

from app.deps import DbSession
from app.models import Cel, Gyakorlat
from app.shema.edzes import GyakorlatPublic
from app.shema.felhasznalo import CelPublic

router = APIRouter(prefix="/api", tags=["edzes"])


@router.get("/gyakorlatok", response_model=list[GyakorlatPublic])
def gyakorlatok(db: DbSession, target: str | None = None):
    lekerdezes = select(Gyakorlat).order_by(Gyakorlat.nev)
    if target is not None:
        lekerdezes = lekerdezes.where(Gyakorlat.target == target)
    return db.scalars(lekerdezes).all()


@router.get("/celok", response_model=list[CelPublic])
def celok(db: DbSession):
    return db.scalars(select(Cel).order_by(Cel.nev)).all()