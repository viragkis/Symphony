#edzesterv generalasa ciklus alapjan
#celtol fugg az ismetlesek szama, intenzitast valasztja a fazis alapjan
#izomcsoportok terhelese megegyezzen heti bontasban
#
#felepites (mint a fazis.py-nal): az adatbazishoz csak par fuggveny er hozza,
#a valasztas logikaja tiszta fuggvenyekben van, igy sima listakkal tesztelheto
import math
import random
from dataclasses import dataclass
from datetime import date, timedelta

from sqlalchemy import case, delete, func, or_, select
from sqlalchemy.orm import Session

from app.models import (
    AjanlasVisszajelzes,
    Cel,
    Edzesterv,
    EdzestervGyakorlat,
    Gyakorlat,
    felhasznalo_cel,
)
from app.models.konstansok import INTENZITASOK, TARGETEK

HETI_ALKALOM = 3            # kesobb a felhasznalo adja meg
GYAKORLAT_TARGETENKENT = 2  # hany gyakorlat jut egy izomcsoportra egy edzesen
ALAP_CEL = "altalanos"      # ha a felhasznalo meg nem valasztott celt

# a celtol fugg a sorozat, az ismetlesszam es a pihenoido
CEL_PARAMETEREK = {
    "fogyas":       {"sorozat": 3, "ismetles": 15, "pihenoido_mp": 30},
    "tomegnoveles": {"sorozat": 4, "ismetles": 8,  "pihenoido_mp": 90},
    "altalanos":    {"sorozat": 3, "ismetles": 12, "pihenoido_mp": 60},
}

# a fazis donti el, milyen intenzitasu gyakorlatok johetnek (a sorrend: elonyben reszesitett elol)
FAZIS_INTENZITAS = {
    "menstruacio":  ("alacsony",),
    "follikularis": ("kozepes", "magas"),
    "ovulacio":     ("magas", "kozepes"),
    "lutealis":     ("kozepes", "alacsony"),
}

# ezeket az izomcsoportokat terheljuk egyenletesen; az egesz_test (HIIT, seta, nyujtas) kimarad
KIEGYENSULYOZOTT = tuple(t for t in TARGETEK if t != "egesz_test")


@dataclass
class TervElem:
    gyakorlat_id: int
    sorozat: int
    ismetles: int
    pihenoido_mp: int


# ---------- kedveltseg (visszajelzesek alapjan) ----------

SULY_LEPES = 0.5   # egy "tetszik" ennyivel noveli, egy "nem_tetszik" ennyivel csokkenti a sulyt
MIN_SULY = 0.2     # a nem kedvelt gyakorlat sem tunik el teljesen
MAX_SULY = 3.0     # a kedvelt gyakorlat sem nyomja el a tobbit


def suly(pont: int) -> float:
    return min(MAX_SULY, max(MIN_SULY, 1 + SULY_LEPES * pont))


def kedveltseg(db, felhasznalo_id: int) -> dict[int, int]:
    #gyakorlat_id -> (tetszik - nem_tetszik) pont a felhasznalo gyakorlatonkenti visszajelzeseibol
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

# tiszta logika: nincs adatbazis, listakkal tesztelheto 

def eszkozok_listaja(szoveg: str | None) -> list[str]:
    #'kezisulyzo,edzoterem' -> ['kezisulyzo', 'edzoterem']
    elemek = [e.strip() for e in (szoveg or "").split(",") if e.strip()]
    if "edzoterem" in elemek and "kezisulyzo" not in elemek:
        elemek.append("kezisulyzo")  # az edzoteremben kezisulyzo is van
    return elemek


def szomszedos_intenzitasok(engedett: tuple[str, ...]) -> set[str]:
    #az engedett intenzitasok kozvetlen szomszedai (pl. ('alacsony',) -> {'kozepes'})
    szomszedok = set()
    for intenzitas in engedett:
        index = INTENZITASOK.index(intenzitas)
        for kozeli in (index - 1, index + 1):
            if 0 <= kozeli < len(INTENZITASOK):
                szomszedok.add(INTENZITASOK[kozeli])
    return szomszedok - set(engedett)


def jeloltek(osszes: list[Gyakorlat], fazis: str) -> dict[str, list[Gyakorlat]]:
    #target -> a fazishoz illo gyakorlatok. Ha egy izomcsoportnak nincs gyakorlata az engedett
    #intenzitasban, a szomszedos intenzitas a tartalek; ha ott sincs, az izomcsoport kimarad.
    engedett = FAZIS_INTENZITAS[fazis]
    tartalek = szomszedos_intenzitasok(engedett)
    csoportok: dict[str, list[Gyakorlat]] = {}
    for target in KIEGYENSULYOZOTT:
        sajat = [g for g in osszes if g.target == target]
        talalat = [g for g in sajat if g.intenzitas in engedett]
        if not talalat:
            talalat = [g for g in sajat if g.intenzitas in tartalek]
        if talalat:
            csoportok[target] = talalat
    return csoportok


def targetek_kivalasztasa(terheles: dict[str, int], elerheto, darab: int, rng: random.Random) -> list[str]:
    #a legkevesbe terhelt izomcsoportok; egyenlo terhelesnel veletlen a sorrend
    sorrend = sorted(elerheto, key=lambda t: (terheles.get(t, 0), rng.random()))
    return sorrend[:darab]


def gyakorlatok_valasztasa(jeloltek: list[Gyakorlat], kedveltseg: dict[int, int], darab: int, rng: random.Random) -> list[Gyakorlat]:
    #sulyozott veletlen valasztas visszatevés nelkul: a kedvelt gyakorlat nagyobb esellyel jon
    marad = list(jeloltek)
    valasztott = []
    for _ in range(min(darab, len(marad))):
        sulyok = [suly(kedveltseg.get(g.id, 0)) for g in marad]
        gyakorlat = rng.choices(marad, weights=sulyok, k=1)[0]
        marad.remove(gyakorlat)
        valasztott.append(gyakorlat)
    return valasztott


def edzes_ajanlas_regi(osszes: list[Gyakorlat], terheles: dict[str, int], kedveltseg: dict[int, int], fazis: str, cel_nev: str, rng: random.Random | None = None,) -> list[TervElem]:
    #egy edzes: a legkevesbe terhelt izomcsoportokbol gyakorlatok, a cel szerinti sorozat/ismetles szammal
    rng = rng or random.Random()
    csoportok = jeloltek(osszes, fazis)

    # 3 alkalom / het mellett egy edzesre az izomcsoportok harmada jut
    darab_target = math.ceil(len(KIEGYENSULYOZOTT) / HETI_ALKALOM)
    targetek = targetek_kivalasztasa(terheles, csoportok.keys(), darab_target, rng)

    parameterek = CEL_PARAMETEREK.get(cel_nev, CEL_PARAMETEREK[ALAP_CEL])
    elemek = []
    for target in targetek:
        for gyakorlat in gyakorlatok_valasztasa(csoportok[target], kedveltseg, GYAKORLAT_TARGETENKENT, rng):
            elemek.append(TervElem(gyakorlat_id=gyakorlat.id, sorozat=parameterek["sorozat"], ismetles=parameterek["ismetles"],pihenoido_mp=parameterek["pihenoido_mp"],))
    return elemek


#adatbazis-hozzaferes 

def gyakorlatok(db: Session, eszkozok: list[str]) -> list[Gyakorlat]:
    #a felhasznalo eszkozeivel vegezheto gyakorlatok (az eszkoz nelkuliek = sajat testsuly mindig jok)
    feltetel = Gyakorlat.eszkoz.is_(None)
    if eszkozok:
        feltetel = or_(feltetel, Gyakorlat.eszkoz.in_(eszkozok))
    return list(db.scalars(select(Gyakorlat).where(feltetel)).all())


def heti_terheles(db: Session, felhasznalo_id: int, ettol: date) -> dict[str, int]:
    #target -> hany gyakorlat jutott ra az 'ettol' naptol generalt edzesekben
    sorok = db.execute(
        select(Gyakorlat.target, func.count())
        .select_from(EdzestervGyakorlat)
        .join(Edzesterv, Edzesterv.id == EdzestervGyakorlat.edzesterv_id)
        .join(Gyakorlat, Gyakorlat.id == EdzestervGyakorlat.gyakorlat_id)
        .where(Edzesterv.felhasznalo_id == felhasznalo_id, Edzesterv.letrehozas_datum >= ettol,EdzestervGyakorlat.elvegzett.is_(True),)
        .group_by(Gyakorlat.target)
    ).all()
    return {target: int(darab) for target, darab in sorok}


def felhasznalo_cele(db: Session, felhasznalo_id: int) -> Cel | None:
    #a felhasznalo (elso) celja; None, ha meg nem valasztott
    return db.scalars(
        select(Cel)
        .join(felhasznalo_cel, felhasznalo_cel.c.cel_id == Cel.id)
        .where(felhasznalo_cel.c.felhasznalo_id == felhasznalo_id)
        .order_by(Cel.id)
    ).first()


def edzesterv_generalas(db: Session, felhasznalo, fazis: str, ma: date | None = None, rng: random.Random | None = None) -> Edzesterv:
    #osszeallit es elment egy edzest; ValueError, ha nincs megfelelo gyakorlat
    ma = ma or date.today()
    cel = felhasznalo_cele(db, felhasznalo.id)

    elemek = edzes_ajanlas_regi(
        osszes=gyakorlatok(db, eszkozok_listaja(felhasznalo.eszkozok)),
        terheles=heti_terheles(db, felhasznalo.id, ma - timedelta(days=6)),  # a mai nappal egyutt 7 nap
        kedveltseg=kedveltseg(db, felhasznalo.id),
        fazis=fazis,
        cel_nev=cel.nev if cel else ALAP_CEL,
        rng=rng,
    )
    if not elemek:
        raise ValueError("Nincs megfelelo gyakorlat az eszkozeidhez es a fazishoz")

    terv = Edzesterv(felhasznalo_id=felhasznalo.id, letrehozas_datum = ma, fazis=fazis, cel_id=cel.id if cel else None)
    db.add(terv)
    db.flush()  # igy mar van terv.id
    for sorrend, elem in enumerate(elemek, start=1):
        db.add(
            EdzestervGyakorlat(
                edzesterv_id=terv.id,
                sorrend=sorrend,
                gyakorlat_id=elem.gyakorlat_id,
                sorozatok=elem.sorozat,
                ismetlesek=elem.ismetles,
                pihenoido_mp=elem.pihenoido_mp,
            )
        )
    db.commit()
    db.refresh(terv)
    return terv

def erintetlen_mai_terv_torlese(db: Session, felhasznalo_id: int, ma: date | None = None) -> None:
    #profilvaltozas utan a mai (vagy annal ujabb), meg ERINTETLEN tervet eldobjuk, igy a
    #kovetkezo GET /api/edzesterv/mai az uj eszkozokkel / celral ujat general.
    #erintetlen = nincs kipipalt gyakorlata es nincs ertekelese. Nem commitol: a hivo teszi.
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