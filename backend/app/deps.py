#fuggosegek megadasa
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Felhasznalo

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(request: Request, db: DbSession) -> Felhasznalo:
    #A munkamenetbol kiolvassa a bejelentkezett felhasznalot, kulonben 401
    felhasznalo_id = request.session.get("felhasznalo_id")
    felhasznalo = db.get(Felhasznalo, felhasznalo_id) if felhasznalo_id else None
    if felhasznalo is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Nincs bejelentkezve")
    return felhasznalo


CurrentUser = Annotated[Felhasznalo, Depends(get_current_user)]