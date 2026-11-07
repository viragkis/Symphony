from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
)

from app.db import Base
from app.models.konstansok import FAZISOK, in_lista


class Ciklus(Base):
    __tablename__ = "ciklus"
    __table_args__ = (Index("idx_ciklus_felhasznalo", "felhasznalo_id"),)

    id = Column(Integer, primary_key=True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalo.id", ondelete="CASCADE"), nullable=False)
    kezdo_datum = Column(Date, nullable=False)
    zaro_datum = Column(Date)
    hossz_nap = Column(Integer)
    verzes_nap = Column(SmallInteger)


class FazisBecsles(Base):
    __tablename__ = "fazis_becsles"
    __table_args__ = (
        UniqueConstraint("felhasznalo_id", "datum"),
        CheckConstraint(in_lista("fazis", FAZISOK), name="fazis_ertek"),
        CheckConstraint("bizonyossag BETWEEN 0 AND 1", name="bizonyossag_tartomany"),
    )

    id = Column(Integer, primary_key=True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalo.id", ondelete="CASCADE"), nullable=False)
    datum = Column(Date, nullable=False)
    fazis = Column(String(20), nullable=False)
    bizonyossag = Column(Numeric(3, 2))  # 0.00 - 1.00


class NapiBejegyzes(Base):
    __tablename__ = "napi_bejegyzes"
    __table_args__ = (
        UniqueConstraint("felhasznalo_id", "datum"),
        CheckConstraint("hangulat BETWEEN 1 AND 5", name="hangulat_tartomany"),
        CheckConstraint("energiaszint BETWEEN 1 AND 5", name="energiaszint_tartomany"),
    )

    id = Column(Integer, primary_key=True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalo.id", ondelete="CASCADE"), nullable=False)
    datum = Column(Date, nullable=False)
    hangulat = Column(SmallInteger)
    energiaszint = Column(SmallInteger)
    tunetek = Column(String(200))  # vesszovel elvalasztott lista
    jegyzet = Column(Text)