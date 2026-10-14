"""Az osszes modell importalasa egy helyen.

Az Alembic csak azokat a tablakat latja, amelyek importalva vannak, ezert
minden uj modellt ide is fel kell venni.
"""

from app.models.ciklus import Ciklus, FazisBecsles, NapiBejegyzes
from app.models.edzes import Edzesterv, EdzestervGyakorlat, Gyakorlat
from app.models.felhasznalo import Cel, Felhasznalo, felhasznalo_cel
from app.models.visszajelzes import AjanlasVisszajelzes

__all__ = [
    "AjanlasVisszajelzes",
    "Cel",
    "Ciklus",
    "Edzesterv",
    "EdzestervGyakorlat",
    "FazisBecsles",
    "Felhasznalo",
    "Gyakorlat",
    "NapiBejegyzes",
    "felhasznalo_cel",
]