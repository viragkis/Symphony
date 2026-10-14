from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.konstansok import ERTEKELESEK, VISSZAJELZES_TIPUSOK, in_lista

if TYPE_CHECKING:
    from app.models.felhasznalo import Felhasznalo

class AjanlasVisszajelzes(Base):
    __tablename__ = "ajanlas_visszajelzes"
    __table_args__ = (
        CheckConstraint(in_lista("tipus", VISSZAJELZES_TIPUSOK), name="tipus_ertek"),
        CheckConstraint(in_lista("ertekeles", ERTEKELESEK), name="ertekeles_ertek"),
        Index("idx_ajanlas_visszajelzes_felh", "felhasznalo_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    felhasznalo_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id", ondelete="CASCADE"))
    tipus: Mapped[str] = mapped_column(String(20))
    # recept.id vagy edzesterv.id a tipus szerint - szandekosan nem valodi idegen kulcs
    elem_id: Mapped[int]
    datum: Mapped[date] = mapped_column(Date, server_default=func.current_date())
    ertekeles: Mapped[str | None] = mapped_column(String(20))
    tunet_visszajelzes: Mapped[str | None] = mapped_column(String(200))  # vesszovel elvalasztott lista

    felhasznalo: Mapped["Felhasznalo"] = relationship(back_populates="visszajelzesek")