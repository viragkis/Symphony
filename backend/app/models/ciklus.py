from sqlalchemy import Column, Date,  ForeignKey, Integer, Numeric, SmallInteger, String, Text
from app.db import Base

#ciklus, fazis es napi 
class Ciklus(Base):
    __tablename__ = "ciklus"
    id = Column(Integer, primary_key = True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalo.id", ondelete="CASCADE"), nullable=False)
    kezdo_datum = Column(Date, nullable=False)
    zaro_datum = Column(Date)
    hossz_nap = Column(Integer)
    #indexek

class Fazis_becsles(Base):
    __tablename__ = "FazisBecsles"
    id = Column(Integer, primary_key = True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalo.id", ondelete="CASCADE"), nullable=False)
    datum = Column(Date, nullable=False)
    fazis = Column(String(20), nullable=False)
    bizonyossag = Column(Numeric(3,2))
    #check fazis in Fazis

class Napi_bejegyzes(Base):
    __tablename__ = "NapiBejegyzes"
    id = Column(Integer, primary_key = True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalo.id", ondelete="CASCADE"), nullable=False)
    datum = Column(Date, nullable=False)
    hangulat = Column(SmallInteger)
    energiaszint = Column(SmallInteger)
    tunetek = Column(String(200))
    jegyzet = Column(Text)
    #aiha