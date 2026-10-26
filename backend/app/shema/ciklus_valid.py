from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, null

import models

class CiklusCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    kezdo_datum : date 
    zaro_datum : date | None
    hossz_nap : int | None

    @field_validator("kezdo_datum", "zaro_datum")
    def datum_validator(cls, kezdo, zaro):
        if zaro is not null and zaro < kezdo:
            raise ValueError("A kezdodatum nem lehet kesobb mint a zaro datum")
        return kezdo, zaro

class CiklusPublic(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id : int
    felhasznalo_id : int
    kezdo_datum : date
    zaro_datum : date | None
    hossz_nap : int | None

    @field_validator("kezdo_datum", "zaro_datum")
    def datum_validator(cls, kezdo, zaro):
        if zaro is not null and zaro < kezdo:
            raise ValueError("A kezdodatum nem lehet kesobb mint a zaro datum")
        return kezdo, zaro

class CiklusUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    zaro_datum : date 
    hossz_nap : int 
