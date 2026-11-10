from datetime import date, timedelta

from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ajanlas.edzesterv import edzesterv_generalas
from app.ajanlas.fazis import fazis_becsles
from app.deps import CurrentUser, DbSession
from app.models import Cel, Ciklus, Edzesterv, EdzestervGyakorlat, Gyakorlat
from app.shema.edzes import (
    EdzestervGyakorlatPublic,
    EdzestervGyakorlatUpdate,
    EdzestervPublic,
    GyakorlatPublic,
)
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

def terv_valasz(db: Session, terv: Edzesterv) -> EdzestervPublic:
    #az edzesterv a gyakorlatok adataival egyutt (nev, leiras...), sorrendben
    sorok = db.execute(
        select(EdzestervGyakorlat, Gyakorlat)
        .join(Gyakorlat, Gyakorlat.id == EdzestervGyakorlat.gyakorlat_id)
        .where(EdzestervGyakorlat.edzesterv_id == terv.id)
        .order_by(EdzestervGyakorlat.sorrend)
    ).all()
    cel = db.get(Cel, terv.cel_id) if terv.cel_id else None
    return EdzestervPublic(
        id=terv.id,
        letrehozas_datum=terv.letrehozas_datum,
        fazis=terv.fazis,
        cel=cel.nev if cel else None,
        elvegzett=bool(sorok) and all(eg.elvegzett for eg, _ in sorok),
        gyakorlatok=[
            EdzestervGyakorlatPublic(
                sorrend=eg.sorrend,
                gyakorlat_id=g.id,
                nev=g.nev,
                leiras=g.leiras,
                eszkoz=g.eszkoz,
                intenzitas=g.intenzitas,
                target=g.target,
                sorozatok=eg.sorozatok,
                ismetlesek=eg.ismetlesek,
                pihenoido_mp=eg.pihenoido_mp,
                elvegzett=eg.elvegzett,
                ertekeles =eg.ertekeles,
            )
            for eg, g in sorok
        ],
    )


@router.get("/edzesterv/mai", response_model=EdzestervPublic)
def mai_edzesterv(felhasznalo: CurrentUser, db: DbSession, datum: date | None = None):
    #a nap edzese: ha mar van, azt adja vissza; ha meg nincs, a fazis alapjan general egyet
    if datum is None:
        datum = date.today()
    if datum > date.today() + timedelta(days=1):
        raise HTTPException(422, "A datum nem lehet a jovoben")

    terv = db.scalar(select(Edzesterv).where(Edzesterv.felhasznalo_id == felhasznalo.id, Edzesterv.letrehozas_datum == datum).order_by(Edzesterv.id.desc()))
    if terv is None:
        ciklusok = db.scalars(
            select(Ciklus)
            .where(Ciklus.felhasznalo_id == felhasznalo.id, Ciklus.kezdo_datum <= datum)
            .order_by(Ciklus.kezdo_datum.desc())
        ).all()
        if not ciklusok:
            raise HTTPException(404, "nincs rogzitett ciklus erre a napra")
        try:
            fazis = fazis_becsles(ciklusok, ciklusok[0].kezdo_datum, datum).fazis
        except ValueError as hiba:
            raise HTTPException(422, str(hiba))   # a ciklus tul regi: valoszinuleg ujabb kezdodott
        try:
            terv = edzesterv_generalas(db, felhasznalo, fazis, ma=datum)
        except ValueError as hiba:
            raise HTTPException(409, str(hiba))   # nincs a fazishoz es az eszkozokhoz illo gyakorlat
    return terv_valasz(db, terv)


@router.patch("/edzesterv/{terv_id}/gyakorlatok/{sorrend}", response_model=EdzestervPublic)
def gyakorlat_jeloles(terv_id: int, sorrend: int, adat: EdzestervGyakorlatUpdate, felhasznalo: CurrentUser, db: DbSession):
    #egy gyakorlat elvegzettnek jeloles / visszavonas
    terv = db.scalar(select(Edzesterv).where(Edzesterv.id == terv_id, Edzesterv.felhasznalo_id == felhasznalo.id))
    sor = db.get(EdzestervGyakorlat, (terv_id, sorrend)) if terv is not None else None
    if sor is None:
        raise HTTPException(404, "Nincs ilyen gyakorlat az edzesben")
    valtozasok = adat.model_dump(exclude_unset=True)
    if not valtozasok or valtozasok.get("elvegzett", True) is None:
        raise HTTPException(422, "Nincs modositando mezo")   # az elvegzett NOT NULL
    for mezo, ertek in valtozasok.items():
        setattr(sor, mezo, ertek)
    db.commit()
    return terv_valasz(db, terv)