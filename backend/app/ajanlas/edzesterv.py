#edzesterv generalasa ciklus alapjan
#celtol fugg az ismetlesek szama, intenzitastvalasztja a fazis alapjan
#izomcsoportok terhelese megegyezzen heti bontasban -- a celnel egy heti alkalom
from sqlalchemy import case, func, select

from app.models import AjanlasVisszajelzes, EdzestervGyakorlat, Gyakorlat, Edzesterv, Felhasznalo, FazisBecsles 
from app.models.konstansok import ESZKOZOK
from app.deps import CurrentUser, DbSession


def edzes_ajanlas():
    pass

#visszaadja a gyakorlatok listat (eszkoz alapjan) -> ebbol lesznek kivalasztva izomcsoport alapjan - majd fazis alapján 
#egyedul ez fer az adatbazishoz
#def gyakorlatok(felhasznalo : CurrentUser, eszkozok : list[str] | None = None, db : DbSession)-> list[Gyakorlat]:
    #if eszkozok is not None:
    #pass



SULY_LEPES = 0.5   # egy "tetszik" ennyivel noveli, egy "nem_tetszik" ennyivel csokkenti a sulyt
MIN_SULY = 0.2     # a nem kedvelt gyakorlat sem tunik el teljesen
MAX_SULY = 3.0     # a kedvelt gyakorlat sem nyomja el a tobbit

def suly(pont: int) -> float:
    return min(MAX_SULY, max(MIN_SULY, 1 + SULY_LEPES * pont))

def kedveltseg(db, felhasznalo_id: int) -> dict[int, int]:
    #gyakorlat_id -> (tetszik - nem_tetszik) pont a felhasznalo visszajelzeseibol.
    pont = case(
        (AjanlasVisszajelzes.ertekeles == "tetszik", 1),
        (AjanlasVisszajelzes.ertekeles == "nem_tetszik", -1),
        else_=0,
    )
    sorok = db.execute(select(EdzestervGyakorlat.gyakorlat_id, func.sum(pont)).join(AjanlasVisszajelzes, AjanlasVisszajelzes.elem_id == EdzestervGyakorlat.edzesterv_id,).where(AjanlasVisszajelzes.felhasznalo_id == felhasznalo_id, AjanlasVisszajelzes.tipus == "edzesterv",).group_by(EdzestervGyakorlat.gyakorlat_id)).all()
    return {gyakorlat_id: int(osszeg) for gyakorlat_id, osszeg in sorok}