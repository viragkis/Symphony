from dataclasses import dataclass, field
from datetime import date

from app.ajanlas.szabalyok import NAP_TIPUSOK, SZABALYOK


@dataclass(frozen=True)
class Ok:
    # egy dontes nyoma: melyik szabaly (R2), mi volt az ertek, es a kesz mondat
    szabaly: str
    ertek: str
    szoveg: str

    def __post_init__(self):
        if self.szabaly not in SZABALYOK:
            raise ValueError(f"ismeretlen szabaly: {self.szabaly}")


@dataclass
class TervElem:
    gyakorlat_id: int
    sorozat: int
    ismetles: int
    pihenoido_mp: int
    okok: list[Ok] = field(default_factory=list)


@dataclass
class Edzesnap:
    datum: date
    tipus: str  # NAP_TIPUSOK valamelyike
    fazis: str
    elemek: list[TervElem] = field(default_factory=list)
    okok: list[Ok] = field(default_factory=list)

    def __post_init__(self):
        if self.tipus not in NAP_TIPUSOK:
            raise ValueError(f"ismeretlen naptipus: {self.tipus}")