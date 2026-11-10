from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.konstansok import ERTEKELESEK, INTENZITASOK, TARGETEK


class GyakorlatPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id : int
    nev : str = Field(min_length=1, max_length=100)
    leiras : str | None
    eszkoz : str | None = Field(default = None, max_length=100)
    intenzitas : str = Field(min_length=1, max_length=20)
    target : str = Field(min_length=1, max_length=30)

    @field_validator("intenzitas")
    @classmethod
    def intenzitas_valid(cls, ertek):
        if ertek not in INTENZITASOK:
            raise ValueError("Nem valid intenzitas ertek")
        return ertek

    @field_validator("target")
    @classmethod
    def target_valid(cls, ertek):
        if ertek not in TARGETEK:
            raise ValueError("Nem valid target ertek")
        return ertek

class EdzestervGyakorlatPublic(BaseModel):
    sorrend : int
    gyakorlat_id : int
    nev : str
    leiras : str | None
    eszkoz : str | None
    intenzitas : str
    target : str
    sorozatok : int | None
    ismetlesek : int | None
    pihenoido_mp : int | None
    elvegzett : bool
    ertekeles : str | None


class EdzestervPublic(BaseModel):
    id : int
    letrehozas_datum : date
    fazis : str | None
    cel : str | None          # a cel neve (pl. 'fogyas'), ha a felhasznalo valasztott
    elvegzett : bool          # akkor igaz, ha a terv minden gyakorlata elvegzett
    gyakorlatok : list[EdzestervGyakorlatPublic]


class EdzestervGyakorlatUpdate(BaseModel):
    # PATCH: csak a megkuldott mezo valtozik; "ertekeles": null torli a visszajelzest
    elvegzett : bool | None = None
    ertekeles : str | None = None

    @field_validator("ertekeles")
    @classmethod
    def ertekeles_valid(cls, ertek):
        if ertek is not None and ertek not in ERTEKELESEK:
            raise ValueError("Nem valid ertekeles")
        return ertek