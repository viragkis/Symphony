from sqlalchemy import Column, Date, ForeignKey, Integer, Numeric, String, Table, func

from app.db import Base

# Tiszta kapcsolotabla (nincs benne extra oszlop), ezert Table, nem osztaly.
felhasznalo_cel = Table(
    "felhasznalo_cel",
    Base.metadata,
    Column(
        "felhasznalo_id",
        ForeignKey("felhasznalo.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("cel_id", ForeignKey("cel.id", ondelete="CASCADE"), primary_key=True),
)


class Felhasznalo(Base):
    __tablename__ = "felhasznalo"

    id = Column(Integer, primary_key=True)
    nev = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False, unique=True)
    jelszo_hash = Column(String(255), nullable=False)
    szuletesi_datum = Column(Date)
    testsuly = Column(Numeric(5, 2))  # kg
    magassag = Column(Numeric(5, 2))  # cm
    allergiak = Column(String(200))  # vesszovel elvalasztott lista
    eszkozok = Column(String(200))
    regisztracio_datum = Column(
        Date, nullable=False, server_default=func.current_date()
    )


class Cel(Base):
    __tablename__ = "cel"

    id = Column(Integer, primary_key=True)
    nev = Column(String(50), nullable=False, unique=True)  # pl. 'fogyas'