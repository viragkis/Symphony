#adatok validalasa
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def _szuletesi_datum(ertek: date | None) -> date | None:
    #a szuletesi datum nem lehet jovobeli datum
    if ertek is not None and ertek > date.today():
        raise ValueError("szuletesi datum nem lehet jovobeli")
    return ertek

#felhasznaloi regisztracio
class FelhasznaloCreate(BaseModel):

    #szovegbol whitespace-ek levagasa
    model_config = ConfigDict(str_strip_whitespace=True)

    #adatok:
    nev : str = Field(min_length=1, max_length=100)
    email : EmailStr
    szuletesi_datum : date | None = None
    testsuly : Decimal | None = Field(default=None, gt=0, lt=500, max_digits=5, decimal_places=2)
    magassag : Decimal | None = Field(default=None, gt=0, lt=250, max_digits=5, decimal_places=2)
    allergiak : str | None = Field(default=None, max_length=200)

    @field_validator("szuletesi_datum")
    @classmethod
    def szul_datum_ellenorzes(cls, ertek):
        return _szuletesi_datum(ertek)

    @field_validator("testsuly", "magassag")
    @classmethod
    def non_negative(cls, ertek):
        if ertek < 0:
            raise ValueError("Pozitiv ertek kell hogy legyen")

#felhasznalo modositasa
class FelhasznaloUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nev : str = Field(min_length=1, max_length=100)
    szuletesi_datum : date | None = None
    testsuly : Decimal | None = Field(default=None, gt=0, lt=500, max_digits=5, decimal_places=2)
    magassag : Decimal | None = Field(default=None, gt=0, lt=250, max_digits=5, decimal_places=2)
    allergiak : str | None = Field(default=None, max_length=200)

    @field_validator("szuletesi_datum")
    @classmethod
    def szul_datum_ellenorzes(cls, ertek):
        return _szuletesi_datum(ertek)

    @field_validator("testsuly", "magassag")
    def non_negative(cls, ertek):
        if ertek < 0:
            raise ValueError("Pozitiv ertek kell hogy legyen")

#amit a szerver vissazad
class FelhasznaloPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nev: str
    email: EmailStr
    szuletesi_datum: date | None
    testsuly: Decimal | None
    magassag: Decimal | None
    allergiak: str | None
    regisztracio_datum: date

class CelPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    nev: str