from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.konstansok import FAZISOK, in_lista

if TYPE_CHECKING:
    from app.models.felhasznalo import Felhasznalo


class Ciklus(Base):
    __tablename__ = "ciklus"
    __table_args__ = (Index("idx_ciklus_felhasznalo", "felhasznalo_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    felhasznalo_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id", ondelete="CASCADE"))
    kezdo_datum: Mapped[date] = mapped_column(Date)
    zaro_datum: Mapped[date | None] = mapped_column(Date)  # NULL, amig a kovetkezo ciklus el nem kezdodik
    hossz_nap: Mapped[int | None]

    felhasznalo: Mapped["Felhasznalo"] = relationship(back_populates="ciklusok")


class FazisBecsles(Base):
    __tablename__ = "fazis_becsles"
    __table_args__ = (
        CheckConstraint(in_lista("fazis", FAZISOK), name="fazis_ertek"),
        CheckConstraint("bizonyossag BETWEEN 0 AND 1", name="bizonyossag_tartomany"),
        UniqueConstraint("felhasznalo_id", "datum"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    felhasznalo_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id", ondelete="CASCADE"))
    datum: Mapped[date] = mapped_column(Date)
    fazis: Mapped[str] = mapped_column(String(20))
    bizonyossag: Mapped[Decimal | None] = mapped_column(Numeric(3, 2))

    felhasznalo: Mapped["Felhasznalo"] = relationship(back_populates="fazis_becslesek")


class NapiBejegyzes(Base):
    __tablename__ = "napi_bejegyzes"
    __table_args__ = (
        CheckConstraint("hangulat BETWEEN 1 AND 5", name="hangulat_tartomany"),
        CheckConstraint("energiaszint BETWEEN 1 AND 5", name="energiaszint_tartomany"),
        UniqueConstraint("felhasznalo_id", "datum"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    felhasznalo_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id", ondelete="CASCADE"))
    datum: Mapped[date] = mapped_column(Date)
    hangulat: Mapped[int | None] = mapped_column(SmallInteger)
    energiaszint: Mapped[int | None] = mapped_column(SmallInteger)
    tunetek: Mapped[str | None] = mapped_column(String(200))  # vesszovel elvalasztott lista
    jegyzet: Mapped[str | None] = mapped_column(Text)

    felhasznalo: Mapped["Felhasznalo"] = relationship(back_populates="napi_bejegyzesek")