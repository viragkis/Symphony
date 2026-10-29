from fastapi import FastAPI
from sqlalchemy import text
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.deps import DbSession
from app.routers import auth, ciklus, edzes, naplo
from app.routers import ajanlo, auth, ciklus, edzes, naplo

app = FastAPI(title="Symphony API")

# a bejelentkezes alairt sutiben (munkamenetben) tarolodik
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    max_age=settings.session_max_age_sec,
    same_site="lax",
    https_only=False,  # eles (https) kornyezetben True
)

app.include_router(auth.router)
app.include_router(ciklus.router)
app.include_router(naplo.router)
app.include_router(edzes.router)
app.include_router(ajanlo.router)

@app.get("/api/health")
def health(db: DbSession):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}