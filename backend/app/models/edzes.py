from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    ForeignKey,
    Integer,
    String,
    Text,
    false,
    func,
)

from app.db import Base
from app.models.konstansok import ERTEKELESEK, INTENZITASOK, TARGETEK, in_lista


class Gyakorlat(Base):
    __tablename__ = "gyakorlat"
    __table_args__ = (
        CheckConstraint(in_lista("intenzitas", INTENZITASOK), name="intenzitas_ertek"),
        CheckConstraint(in_lista("target", TARGETEK), name="target_ertek"),
    )

    id = Column(Integer, primary_key=True)
    nev = Column(String(100), nullable=False)
    leiras = Column(Text)
    eszkoz = Column(String(100))
    intenzitas = Column(String(20), nullable = False)
    # elsodleges izomcsoport; 'egesz_test' = joga, nyujtas, seta, HIIT
    target = Column(String(30), nullable=False)


class Edzesterv(Base):
    __tablename__ = "edzesterv"
    id = Column(Integer, primary_key=True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalo.id", ondelete="CASCADE"), nullable=False)
    letrehozas_datum = Column(Date, nullable=False, server_default=func.current_date())
    fazis = Column(String(20))
    cel_id = Column(Integer, ForeignKey("cel.id", ondelete="SET NULL"))


class EdzestervGyakorlat(Base):
    __tablename__ = "edzesterv_gyakorlat"
    __table_args__ = (CheckConstraint(in_lista("ertekeles", ERTEKELESEK), name="ertekeles_ertek"),)
    edzesterv_id = Column(Integer, ForeignKey("edzesterv.id", ondelete="CASCADE"), primary_key=True)
    sorrend = Column(Integer, primary_key=True, autoincrement=False)
    gyakorlat_id = Column(Integer, ForeignKey("gyakorlat.id", ondelete="RESTRICT"), nullable=False)
    sorozatok = Column(Integer)
    ismetlesek = Column(Integer)
    pihenoido_mp = Column(Integer)
    elvegzett = Column(Boolean, nullable=False, server_default=false())
    ertekeles = Column(String(20))  # NULL = nincs visszajelzes; 'tetszik' / 'nem_tetszik'