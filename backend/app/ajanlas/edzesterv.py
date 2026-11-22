# (csak az edzesterv_generalas es az importok valtoztak az eredetihez kepest)
# Az edzesterv adatbazis-reteg: a heti terv a tiszta algoritmusbol (algoritmus.py) jon,
# itt csak betoltjuk a bemenetet, es elmentjuk az eredmenyt.
# Az indoklast nem taroljuk: az export_terv.py-val a dolgozathoz kinyerheto.
from datetime import date, timedelta

from sqlalchemy import case, delete, func, or_, select
from sqlalchemy.orm import Session

from app.ajanlas.algoritmus import heti_terv
from app.ajanlas.fazis import fazis_becsles
from app.models import Cel, Ciklus, Edzesterv, EdzestervGyakorlat, Gyakorlat, NapiBejegyzes, felhasznalo_cel


def kedveltseg(db: Session, felhasznalo_id: int) -> dict[int, int]:
    # gyakorlat_id -> (tetszik - nem_tetszik) pont a felhasznalo visszajelzeseibol
    pont = case(
        (EdzestervGyakorlat.ertekeles == "tetszik", 1),
        (EdzestervGyakorlat.ertekeles == "nem_tetszik", -1),
        else_=0,
    )
    sorok = db.execute(
        select(EdzestervGyakorlat.gyakorlat_id, func.sum(pont))
        .join(Edzesterv, Edzesterv.id == EdzestervGyakorlat.edzesterv_id)
        .where(Edzesterv.felhasznalo_id == felhasznalo_id)
        .group_by(EdzestervGyakorlat.gyakorlat_id)
    ).all()
    return {gyakorlat_id: int(osszeg) for gyakorlat_id, osszeg in sorok}


def felhasznalo_cele(db: Session, felhasznalo_id: int) -> Cel | None:
    # a felhasznalo (elso) celja; None, ha meg nem valasztott
    return db.scalars(
        select(Cel)
        .join(felhasznalo_cel, felhasznalo_cel.c.cel_id == Cel.id)
        .where(felhasznalo_cel.c.felhasznalo_id == felhasznalo_id)
        .order_by(Cel.id)
    ).first()


def edzesterv_generalas(db: Session, felhasznalo, fazis: str, ma: date | None = None, rng=None) -> Edzesterv:
    # a mai edzes az uj, szabalyalapu algoritmusbol (heti_terv); a rng-t mar nem hasznaljuk.
    # ValueError, ha a mai nap nem edzesnap (az uzenet a pihenonap szovege), vagy nincs megfelelo gyakorlat
    ma = ma or date.today()
    kezdo = ma - timedelta(days=ma.weekday())
    cel = felhasznalo_cele(db, felhasznalo.id)

    # a het napjainak fazisa; ahol nem becsulheto, a mai nap fazisa marad
    ciklusok = list(db.scalars(select(Ciklus).where(Ciklus.felhasznalo_id == felhasznalo.id, Ciklus.kezdo_datum <= ma).order_by(Ciklus.kezdo_datum.desc())))
    fazisok = {}
    for i in range(7):
        nap = kezdo + timedelta(days=i)
        ervenyes = [c for c in ciklusok if c.kezdo_datum <= nap]
        try:
            fazisok[nap] = fazis_becsles(ervenyes, ervenyes[0].kezdo_datum, nap).fazis
        except (ValueError, IndexError):
            fazisok[nap] = fazis
    fazisok[ma] = fazis

    elozo_het = set(db.scalars(
        select(EdzestervGyakorlat.gyakorlat_id)
        .join(Edzesterv, Edzesterv.id == EdzestervGyakorlat.edzesterv_id)
        .where(Edzesterv.felhasznalo_id == felhasznalo.id, Edzesterv.letrehozas_datum >= kezdo - timedelta(days=7), Edzesterv.letrehozas_datum < kezdo)
    ))
    energiak = {b.datum: b.energiaszint for b in db.scalars(
        select(NapiBejegyzes).where(NapiBejegyzes.felhasznalo_id == felhasznalo.id, NapiBejegyzes.datum >= kezdo,
                                    NapiBejegyzes.datum <= kezdo + timedelta(days=6), NapiBejegyzes.energiaszint.is_not(None)))}
    eszkozok = [e.strip() for e in (felhasznalo.eszkozok or "").split(",") if e.strip()]

    het = heti_terv(kezdo, fazisok, list(db.scalars(select(Gyakorlat))), eszkozok, cel_nev=cel.nev if cel else None,
                    kedveltseg=kedveltseg(db, felhasznalo.id), elozo_het=elozo_het, energiak=energiak)
    nap = next(n for n in het if n["datum"] == ma)
    if not nap["gyakorlatok"]:
        if nap["tipus"] == "edzes":
            raise ValueError("Nincs megfelelo gyakorlat az eszkozeidhez es a fazishoz")
        raise ValueError(nap["indoklas"][-1].split(": ", 1)[1])   # pihenonap / szabad nap szovege

    terv = Edzesterv(felhasznalo_id=felhasznalo.id, letrehozas_datum=ma, fazis=fazis, cel_id=cel.id if cel else None)
    db.add(terv)
    db.flush()  # igy mar van terv.id
    for sorrend, e in enumerate(nap["gyakorlatok"], start=1):
        db.add(EdzestervGyakorlat(edzesterv_id=terv.id, sorrend=sorrend, gyakorlat_id=e["id"],
                                  sorozatok=e["sorozat"], ismetlesek=e["ismetles"], pihenoido_mp=e["pihenoido_mp"]))
    db.commit()
    db.refresh(terv)
    return terv


def erintetlen_mai_terv_torlese(db: Session, felhasznalo_id: int, ma: date | None = None) -> None:
    # profil- vagy ciklusvaltozas utan a mai (vagy annal ujabb), meg ERINTETLEN tervet eldobjuk,
    # igy a kovetkezo GET /api/edzesterv/mai uj adatokkal generalja a hetet.
    # erintetlen = nincs kipipalt gyakorlata es nincs ertekelese (a gyakorlat nelkuli napok is ilyenek).
    # Nem commitol: a hivo teszi.
    ma = ma or date.today()
    ures_tervek = (
        select(Edzesterv.id)
        .where(Edzesterv.felhasznalo_id == felhasznalo_id, Edzesterv.letrehozas_datum >= ma)
        .where(
            ~select(EdzestervGyakorlat.edzesterv_id)
            .where(
                EdzestervGyakorlat.edzesterv_id == Edzesterv.id,
                or_(EdzestervGyakorlat.elvegzett.is_(True), EdzestervGyakorlat.ertekeles.is_not(None)),
            )
            .exists()
        )
    )
    idk = list(db.scalars(ures_tervek))
    if idk:
        db.execute(delete(EdzestervGyakorlat).where(EdzestervGyakorlat.edzesterv_id.in_(idk)))
        db.execute(delete(Edzesterv).where(Edzesterv.id.in_(idk)))