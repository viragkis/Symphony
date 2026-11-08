from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.deps import CurrentUser, DbSession
from app.models import Felhasznalo
from app.security import hash_pwd, verify_pwd
from app.shema.auth import LoginRequest
from app.shema.felhasznalo import FelhasznaloCreate, FelhasznaloPublic, FelhasznaloUpdate

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=FelhasznaloPublic, status_code=201)
def register(adat : FelhasznaloCreate, db : DbSession):
    mail = adat.email.lower()
    if db.scalar(select(Felhasznalo).where(Felhasznalo.email == mail)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Ez az e-mail cim mar foglalt")

    uj_felhasznalo = Felhasznalo(**adat.model_dump(exclude={"jelszo", "email"}), email = mail, jelszo_hash = hash_pwd(adat.jelszo))
    db.add(uj_felhasznalo)

    try:
        db.commit()
    except IntegrityError: #ket egyideju regisztracio ugyanazzal az emaillel
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "ez az email mar foglalt")
    
    return uj_felhasznalo

@router.post("/login", response_model=FelhasznaloPublic)
def login(adat : LoginRequest, request : Request, db : DbSession):
    felhasznalo = db.scalar(select(Felhasznalo).where(Felhasznalo.email == adat.email.lower()))
    
    #jovobeli tamadasok elkerulese vegett ugyanaz az error megy viszza ha az email, ha a jelszo rossz - ne lehessen kitalalni h milyen email-ek, jelszavak vannak
    if felhasznalo is None or not verify_pwd(adat.jelszo, felhasznalo.jelszo_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "hibas email vagy jelszo")
    
    request.session.clear()
    request.session["felhasznalo_id"]=felhasznalo.id
    return felhasznalo

@router.post("/logout", status_code=204)
def logout(request:Request):
    request.session.clear()

@router.get("/me", response_model=FelhasznaloPublic)
def me(felhasznalo : CurrentUser):
    return felhasznalo

@router.patch("/me", response_model=FelhasznaloPublic)
def me_modositas(adat: FelhasznaloUpdate, felhasznalo: CurrentUser, db: DbSession):
    valtozasok = adat.model_dump(exclude_unset=True)
    if "nev" in valtozasok and valtozasok["nev"] is None:
        raise HTTPException(422, "A nev nem lehet ures")   # NOT NULL oszlop
    for mezo, ertek in valtozasok.items():
        setattr(felhasznalo, mezo, ertek)
    db.commit()
    db.refresh(felhasznalo)
    return felhasznalo