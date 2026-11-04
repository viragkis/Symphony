from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _valid_datum(ertek: date | None) -> date | None:
    if ertek is not None and ertek > date.today():
        raise ValueError("a datum nem lehet jovobeli")
    return ertek

class NapiBejegyzesCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    datum : date
    hangulat : int | None = Field(default = None, ge=1, le=5)
    energiaszint : int | None = Field(default = None, ge=1, le=5)
    tunetek : str | None = Field(default=None, max_length=200)
    jegyzet : str|  None = Field(default=None, max_length=200)

    @field_validator("datum")
    @classmethod
    def datum_ellenorzes(cls, ertek):
        return _valid_datum(ertek)

class NapiBejegyzesPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id : int 
    felhasznalo_id : int
    datum : date
    hangulat : int | None 
    energiaszint : int | None
    tunetek : str | None 
    jegyzet : str|  None 

class NapiBejegyzesUpdate(BaseModel):
    hangulat : int | None = Field(default = None, ge=1, le=5)
    energiaszint : int | None = Field(default = None, ge=1, le=5)
    tunetek : str | None = Field(default=None, max_length=200)
    jegyzet : str|  None = Field(default=None)

class FazisBecslesPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id : int
    datum : date
    fazis : str
    bizonyossag : Decimal | None = Field(ge=0, le=1)

class SzakaszPublic(BaseModel):
    fazis: str
    kezdo_nap: int
    hossz: int

class FazisReszletek(FazisBecslesPublic):
    ciklus_nap: int
    ciklus_hossz: int
    kovetkezo_fazis: str
    napok_a_kovetkezoig: int
    szakaszok : list[SzakaszPublic]