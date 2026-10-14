from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Column, Date, ForeignKey, Numeric, String, Table, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from app.models.ciklus import Ciklus, FazisBecsles, NapiBejegyzes
    from app.models.edzes import Edzesterv
    from app.models.visszajelzes import AjanlasVisszajelzes

# Tiszta kapcsolotabla (nincs benne extra oszlop), ezert Table, nem osztaly.
felhasznalo_cel = Table(
    "felhasznalo_cel",
    Base.metadata,
    Column("felhasznalo_id", ForeignKey("felhasznalo.id", ondelete="CASCADE"), primary_key=True),
    Column("cel_id", ForeignKey("cel.id", ondelete="CASCADE"), primary_key=True),
)


class Felhasznalo(Base):
    __tablename__ = "felhasznalo"

    id: Mapped[int] = mapped_column(primary_key=True)
    nev: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(150), unique=True)
    jelszo_hash: Mapped[str] = mapped_column(String(255))
    szuletesi_datum: Mapped[date | None] = mapped_column(Date)
    testsuly: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))  # kg
    magassag: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))  # cm
    allergiak: Mapped[str | None] = mapped_column(String(200))  # vesszovel elvalasztott lista
    regisztracio_datum: Mapped[date] = mapped_column(Date, server_default=func.current_date())

    celok: Mapped[list["Cel"]] = relationship(
        secondary=felhasznalo_cel, back_populates="felhasznalok"
    )
    ciklusok: Mapped[list["Ciklus"]] = relationship(
        back_populates="felhasznalo", cascade="all, delete-orphan", passive_deletes=True
    )
    fazis_becslesek: Mapped[list["FazisBecsles"]] = relationship(
        back_populates="felhasznalo", cascade="all, delete-orphan", passive_deletes=True
    )
    napi_bejegyzesek: Mapped[list["NapiBejegyzes"]] = relationship(
        back_populates="felhasznalo", cascade="all, delete-orphan", passive_deletes=True
    )
    edzestervek: Mapped[list["Edzesterv"]] = relationship(
        back_populates="felhasznalo", cascade="all, delete-orphan", passive_deletes=True
    )
    visszajelzesek: Mapped[list["AjanlasVisszajelzes"]] = relationship(
        back_populates="felhasznalo", cascade="all, delete-orphan", passive_deletes=True
    )


class Cel(Base):
    __tablename__ = "cel"

    id: Mapped[int] = mapped_column(primary_key=True)
    nev: Mapped[str] = mapped_column(String(50), unique=True)  # pl. 'fogyas', 'tomegnoveles'

    felhasznalok: Mapped[list[Felhasznalo]] = relationship(
        secondary=felhasznalo_cel, back_populates="celok"
    )