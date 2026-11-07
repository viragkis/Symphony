from datetime import date

from pydantic import BaseModel


class HetPublic(BaseModel):
    sorszam: int
    kezdet: date
    atlag_energia: float | None
    fazis: str | None
    bejegyzesek: int


class TunetPublic(BaseModel):
    nev: str
    db: int


class RiportPublic(BaseModel):
    tol: date
    ig: date
    hetek: list[HetPublic]
    atlag_ciklushossz: float | None
    ciklusok_szama: int
    tunetek: list[TunetPublic]