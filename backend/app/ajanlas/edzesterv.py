#edzesterv generalasa ciklus alapjan
#celtol fugg az ismetlesek szama, intenzitastvalasztja a fazis alapjan
#izomcsoportok terhelese megegyezzen heti bontasban -- a celnel egy heti alkalom
from sqlalchemy import case, func, select

from app.models import AjanlasVisszajelzes, EdzestervGyakorlat
#celok: 


def edzes_ajanlas():
    pass

#visszaadja a gyakorlatok listat (fazis, eszkoz alapjan) -> ebbol lesznek kivalasztva izomcsoport alapjan
#egyedul ez fer az adatbazishoz
def gyakorlatok():
    pass


def kedveltseg(db, felhasznalo_id: int) -> dict[int, int]:
    #gyakorlat_id -> (tetszik - nem_tetszik) pont a felhasznalo visszajelzeseibol.
    pont = case(
        (AjanlasVisszajelzes.ertekeles == "tetszik", 1),
        (AjanlasVisszajelzes.ertekeles == "nem_tetszik", -1),
        else_=0,
    )
    sorok = db.execute(select(EdzestervGyakorlat.gyakorlat_id, func.sum(pont)).join(AjanlasVisszajelzes, AjanlasVisszajelzes.elem_id == EdzestervGyakorlat.edzesterv_id,).where(AjanlasVisszajelzes.felhasznalo_id == felhasznalo_id, AjanlasVisszajelzes.tipus == "edzesterv",).group_by(EdzestervGyakorlat.gyakorlat_id)).all()
    return {gyakorlat_id: int(osszeg) for gyakorlat_id, osszeg in sorok}