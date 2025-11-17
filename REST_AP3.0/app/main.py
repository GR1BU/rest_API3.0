# app/main.py
from fastapi import FastAPI
from .database import engine, Base
from .routers import router as contacts_router
from .routers_auth import router as auth_router

# створюємо таблиці (для навчання)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Contacts API with Auth", version="1.0.0")

app.include_router(auth_router)
app.include_router(contacts_router)


@app.get("/api/healthchecker")
def health():
    return {"message": "Welcome to FastAPI Contacts API (with auth)"}

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request

limiter = Limiter(key_func=get_remote_address, storage_uri=os.getenv("REDIS_URL", "redis://localhost:6379"))
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

