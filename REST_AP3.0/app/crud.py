# app/crud.py
from sqlalchemy.orm import Session
from . import models, schemas
from typing import List, Optional
from sqlalchemy import or_
from datetime import date, datetime, timedelta

def create_contact(db: Session, contact: schemas.ContactCreate) -> models.Contact:
    db_contact = models.Contact(
        first_name=contact.first_name,
        last_name=contact.last_name,
        email=contact.email,
        phone=contact.phone,
        birthday=contact.birthday,
        extra=contact.extra
    )
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def get_contact(db: Session, contact_id: int) -> Optional[models.Contact]:
    return db.query(models.Contact).filter(models.Contact.id == contact_id).first()

def get_contacts(db: Session, skip: int = 0, limit: int = 100) -> List[models.Contact]:
    return db.query(models.Contact).offset(skip).limit(limit).all()

def update_contact(db: Session, contact_id: int, contact: schemas.ContactUpdate) -> Optional[models.Contact]:
    db_contact = get_contact(db, contact_id)
    if not db_contact:
        return None
    for field, value in contact.dict(exclude_unset=True).items():
        setattr(db_contact, field, value)
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def delete_contact(db: Session, contact_id: int) -> bool:
    db_contact = get_contact(db, contact_id)
    if not db_contact:
        return False
    db.delete(db_contact)
    db.commit()
    return True

def search_contacts(db: Session, q: str, skip: int = 0, limit: int = 100):
    # пошук по first_name, last_name, email (case-insensitive)
    qlike = f"%{q}%"
    return db.query(models.Contact).filter(
        or_(
            models.Contact.first_name.ilike(qlike),
            models.Contact.last_name.ilike(qlike),
            models.Contact.email.ilike(qlike)
        )
    ).offset(skip).limit(limit).all()

def upcoming_birthdays(db: Session, within_days: int = 7):
    """
    Повертає контакти, у яких день народження через <= within_days від сьогодні.
    Ми отримуємо всі контакти з датою народження і фільтруємо в Python (просте для навчальної задачі).
    """
    today = date.today()
    end_date = today + timedelta(days=within_days)
    results = []
    contacts = db.query(models.Contact).filter(models.Contact.birthday.isnot(None)).all()
    for c in contacts:
        b: date = c.birthday
        # наступний день народження (з урахуванням переходу через рік)
        this_year_bday = date(today.year, b.month, b.day)
        if this_year_bday < today:
            next_bday = date(today.year + 1, b.month, b.day)
        else:
            next_bday = this_year_bday
        days_until = (next_bday - today).days
        if 0 <= days_until <= within_days:
            # додаємо поле days_until (можна створити допоміжний об'єкт)
            setattr(c, "days_until_birthday", days_until)
            results.append(c)
    # можна відсортувати за days_until
    results.sort(key=lambda x: getattr(x, "days_until_birthday", 0))
    return results
# app/crud.py
from sqlalchemy.orm import Session
from . import models, schemas
from typing import List, Optional
from sqlalchemy import or_
from datetime import date, datetime, timedelta

# --- User CRUD ---
def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()

def get_user(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_user(db: Session, user: schemas.UserCreate, hashed_password: str) -> models.User:
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Contact CRUD (тільки для конкретного власника) ---
def create_contact(db: Session, contact: schemas.ContactCreate, owner_id: int) -> models.Contact:
    db_contact = models.Contact(
        first_name=contact.first_name,
        last_name=contact.last_name,
        email=contact.email,
        phone=contact.phone,
        birthday=contact.birthday,
        extra=contact.extra,
        owner_id=owner_id
    )
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def get_contact(db: Session, contact_id: int, owner_id: int) -> Optional[models.Contact]:
    return db.query(models.Contact).filter(models.Contact.id == contact_id, models.Contact.owner_id == owner_id).first()

def get_contacts(db: Session, owner_id: int, skip: int = 0, limit: int = 100) -> List[models.Contact]:
    return db.query(models.Contact).filter(models.Contact.owner_id == owner_id).offset(skip).limit(limit).all()

def update_contact(db: Session, contact_id: int, owner_id: int, contact: schemas.ContactUpdate) -> Optional[models.Contact]:
    db_contact = get_contact(db, contact_id, owner_id)
    if not db_contact:
        return None
    for field, value in contact.dict(exclude_unset=True).items():
        setattr(db_contact, field, value)
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def delete_contact(db: Session, contact_id: int, owner_id: int) -> bool:
    db_contact = get_contact(db, contact_id, owner_id)
    if not db_contact:
        return False
    db.delete(db_contact)
    db.commit()
    return True

def search_contacts(db: Session, owner_id: int, q: str, skip: int = 0, limit: int = 100):
    qlike = f"%{q}%"
    return db.query(models.Contact).filter(
        models.Contact.owner_id == owner_id,
        or_(
            models.Contact.first_name.ilike(qlike),
            models.Contact.last_name.ilike(qlike),
            models.Contact.email.ilike(qlike)
        )
    ).offset(skip).limit(limit).all()

def upcoming_birthdays(db: Session, owner_id: int, within_days: int = 7):
    today = date.today()
    end_date = today + timedelta(days=within_days)
    results = []
    contacts = db.query(models.Contact).filter(models.Contact.owner_id == owner_id, models.Contact.birthday.isnot(None)).all()
    for c in contacts:
        b: date = c.birthday
        this_year_bday = date(today.year, b.month, b.day)
        if this_year_bday < today:
            next_bday = date(today.year + 1, b.month, b.day)
        else:
            next_bday = this_year_bday
        days_until = (next_bday - today).days
        if 0 <= days_until <= within_days:
            setattr(c, "days_until_birthday", days_until)
            results.append(c)
    results.sort(key=lambda x: getattr(x, "days_until_birthday", 0))
    return results
