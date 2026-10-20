from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    ForeignKey,
    Index,
    Integer,
    String,
    func,
)

from app.db import Base
from app.models.konstansok import ERTEKELESEK, VISSZAJELZES_TIPUSOK, in_lista


class AjanlasVisszajelzes(Base):
    __tablename__ = "ajanlas_visszajelzes"
    __table_args__ = (
        CheckConstraint(in_lista("tipus", VISSZAJELZES_TIPUSOK), name="tipus_ertek"),
        CheckConstraint(in_lista("ertekeles", ERTEKELESEK), name="ertekeles_ertek"),
        Index("idx_ajanlas_visszajelzes_felh", "felhasznalo_id"),
    )

    id = Column(Integer, primary_key=True)
    felhasznalo_id = Column(Integer, ForeignKey("felhasznalo.id", ondelete="CASCADE"), nullable=False)
    tipus = Column(String(20), nullable=False)
    # recept.id vagy edzesterv.id a tipus szerint - szandekosan nem valodi idegen kulcs
    elem_id = Column(Integer, nullable=False)
    datum = Column(Date, nullable=False, server_default=func.current_date())
    ertekeles = Column(String(20))
    tunet_visszajelzes = Column(String(200))  # vesszovel elvalasztott lista