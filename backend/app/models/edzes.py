from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.konstansok import INTENZITASOK, TARGETEK, in_lista

if TYPE_CHECKING:
    from app.models.felhasznalo import Cel, Felhasznalo
    
class Gyakorlat(Base):
    __tablename__ = "gyakorlat"
    __table_args__ = (
        CheckConstraint(in_lista("intenzitas", INTENZITASOK), name="intenzitas_ertek"),
        CheckConstraint(in_lista("target", TARGETEK), name="target_ertek"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nev: Mapped[str] = mapped_column(String(100))
    leiras: Mapped[str | None] = mapped_column(Text)
    eszkoz: Mapped[str | None] = mapped_column(String(100))
    intenzitas: Mapped[str | None] = mapped_column(String(20))
    target: Mapped[str | None] = mapped_column(String(30))  # elsodleges izomcsoport


class Edzesterv(Base):
    __tablename__ = "edzesterv"

    id: Mapped[int] = mapped_column(primary_key=True)
    felhasznalo_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id", ondelete="CASCADE"))
    letrehozas_datum: Mapped[date] = mapped_column(Date, server_default=func.current_date())
    fazis: Mapped[str | None] = mapped_column(String(20))
    cel_id: Mapped[int | None] = mapped_column(ForeignKey("cel.id", ondelete="SET NULL"))

    felhasznalo: Mapped["Felhasznalo"] = relationship(back_populates="edzestervek")
    cel: Mapped["Cel | None"] = relationship()
    gyakorlatok: Mapped[list["EdzestervGyakorlat"]] = relationship(
        back_populates="edzesterv",
        order_by="EdzestervGyakorlat.sorrend",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class EdzestervGyakorlat(Base):
    __tablename__ = "edzesterv_gyakorlat"

    edzesterv_id: Mapped[int] = mapped_column(
        ForeignKey("edzesterv.id", ondelete="CASCADE"), primary_key=True
    )
    # osszetett kulcs resze, ezert nem automatikusan novekvo
    sorrend: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    gyakorlat_id: Mapped[int] = mapped_column(ForeignKey("gyakorlat.id", ondelete="RESTRICT"))
    sorozatok: Mapped[int | None]
    ismetlesek: Mapped[int | None]
    pihenoido_mp: Mapped[int | None]

    edzesterv: Mapped[Edzesterv] = relationship(back_populates="gyakorlatok")
    gyakorlat: Mapped[Gyakorlat] = relationship()