#adatok validalasa
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.konstansok import ESZKOZOK



def _szuletesi_datum(ertek: date | None) -> date | None:
    #a szuletesi datum nem lehet jovobeli datum
    if ertek is not None and ertek > date.today():
        raise ValueError("szuletesi datum nem lehet jovobeli")
    return ertek

def _eszkozok(ertek: str | None) -> str | None:
    #vesszovel elvalasztott lista; minden elemnek az ESZKOZOK egyike kell legyen
    if ertek is None:
        return None
    elemek = [e.strip() for e in ertek.split(",") if e.strip()]
    for elem in elemek:
        if elem not in ESZKOZOK:
            raise ValueError("Nem valid eszkoz")
    return ",".join(elemek)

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

    jelszo : str = Field(min_length=8, max_length=128)

    @field_validator("szuletesi_datum")
    @classmethod
    def szul_datum_ellenorzes(cls, ertek):
        return _szuletesi_datum(ertek)


#felhasznalo modositasa
class FelhasznaloUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nev : str | None = Field(default = None, min_length=1, max_length=100)
    szuletesi_datum : date | None = None
    testsuly : Decimal | None = Field(default=None, gt=0, lt=500, max_digits=5, decimal_places=2)
    magassag : Decimal | None = Field(default=None, gt=0, lt=250, max_digits=5, decimal_places=2)
    allergiak : str | None = Field(default=None, max_length=200)
    eszkozok : str | None = Field(default=None, max_length=200)

    @field_validator("eszkozok")
    @classmethod
    def eszkozok_ellenorzes(cls, ertek):
        return _eszkozok(ertek)

    @field_validator("szuletesi_datum")
    @classmethod
    def szul_datum_ellenorzes(cls, ertek):
        return _szuletesi_datum(ertek)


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
    eszkozok : str | None
    regisztracio_datum: date

class CelPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    nev: str

class CelValasztas(BaseModel):
    #a felhasznalo celjai (cel azonositok); max 3, ures lista = nincs cel
    cel_idk : list[int] = Field(max_length=3)