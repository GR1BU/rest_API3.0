# app/routers_auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from . import schemas, crud, auth
from .database import get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_email(db, user_in.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User with this email already exists")
    hashed = auth.hash_password(user_in.password)
    user = crud.create_user(db, user_in, hashed_password=hashed)
    return user

@router.post("/login", response_model=schemas.Token)
def login(form_data: schemas.UserCreate, db: Session = Depends(get_db)):
    # тут ми очікуємо JSON {"email": "...", "password": "..."}
    user = crud.get_user_by_email(db, form_data.email)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    access = auth.create_access_token(subject=user.id)
    refresh = auth.create_refresh_token(subject=user.id)
    return schemas.Token(access_token=access, refresh_token=refresh)

@router.post("/refresh", response_model=schemas.Token)
def refresh_token(payload: dict, db: Session = Depends(get_db)):
    """
    Очікує JSON: {"refresh_token": "..."}
    Повертає новий access_token (і новий refresh_token за бажанням)
    """
    token = payload.get("refresh_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="refresh_token required")
    decoded = auth.decode_token(token)
    if not decoded or decoded.get("token_type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    user_id = int(decoded.get("sub"))
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    new_access = auth.create_access_token(subject=user.id)
    new_refresh = auth.create_refresh_token(subject=user.id)
    return schemas.Token(access_token=new_access, refresh_token=new_refresh)
