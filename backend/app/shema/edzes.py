from pydantic import BaseModel, ConfigDict, Field


class GyakorlatPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id : int
    nev : str = Field(min_length=1, max_length=100)
    leiras : str | None
    eszkoz : str | None = Field(default = None, max_length=100)
    intenzitas : str | None = Field(default = None, max_length=20)
    target : str | None = Field(default = None, max_length=30)

class CelPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
        
    id: int
    nev: str