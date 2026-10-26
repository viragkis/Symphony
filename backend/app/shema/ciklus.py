from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CiklusCreate(BaseModel):
    kezdo_datum : date 
    zaro_datum : date | None = None
    hossz_nap : int | None = Field(default=None, gt = 0, lt=100)

    @model_validator(mode="after")
    def datum_sorrend(self):
        if self.zaro_datum is not None and self.zaro_datum < self.kezdo_datum:
            raise ValueError("A zaro datum nem lehet a kezdo datum elott")
        return self

class CiklusPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id : int
    felhasznalo_id : int
    kezdo_datum : date
    zaro_datum : date | None
    hossz_nap : int | None


class CiklusUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    zaro_datum : date | None = None
    hossz_nap : int | None = Field(default=None, gt = 0, lt=100)
