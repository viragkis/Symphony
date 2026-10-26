from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, Text

import models


class GyakorlatPublic(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id : int
    nev : str = Field(min_length=1, max_length=100)
    leiras : Text | None
    eszkoz : str | None = Field(default = None, max_length=100)
    intenzitas : str | None = Field(default = None, max_length=20)
    target : str | None = Field(default = None, max_length=30)

class CelPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
        
    id: int
    nev: str