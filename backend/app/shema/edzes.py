from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.models.konstansok import INTENZITASOK, TARGETEK

class GyakorlatPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id : int
    nev : str = Field(min_length=1, max_length=100)
    leiras : str | None
    eszkoz : str | None = Field(default = None, max_length=100)
    intenzitas : str | None = Field(default = None, max_length=20)
    target : str | None = Field(default = None, max_length=30)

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

class CelPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
        
    id: int
    nev: str