# app/schemas.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date

class ContactBase(BaseModel):
    first_name: str = Field(..., example="Ivan")
    last_name: str = Field(..., example="Ivanov")
    email: EmailStr
    phone: Optional[str] = None
    birthday: Optional[date] = None
    extra: Optional[str] = None

class ContactCreate(ContactBase):
    pass

class ContactUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    birthday: Optional[date] = None
    extra: Optional[str] = None

class ContactOut(ContactBase):
    id: int

    class Config:
        orm_mode = True
# app/schemas.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date, datetime

# --- Contact schemas (як були) ---
class ContactBase(BaseModel):
    first_name: str = Field(..., example="Ivan")
    last_name: str = Field(..., example="Ivanov")
    email: EmailStr
    phone: Optional[str] = None
    birthday: Optional[date] = None
    extra: Optional[str] = None

class ContactCreate(ContactBase):
    pass

class ContactUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    birthday: Optional[date] = None
    extra: Optional[str] = None

class ContactOut(ContactBase):
    id: int
    owner_id: int
    days_until_birthday: Optional[int] = None

    class Config:
        orm_mode = True

# --- User / Auth schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenPayload(BaseModel):
    sub: Optional[int] = None
    exp: Optional[int] = None
    token_type: Optional[str] = None
