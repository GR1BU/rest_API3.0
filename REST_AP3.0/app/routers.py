# app/routers.py
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from . import crud, schemas
from .database import get_db
from .deps import get_current_user

router = APIRouter(prefix="/api/contacts", tags=["contacts"])

@router.post("/", response_model=schemas.ContactOut, status_code=status.HTTP_201_CREATED)
def create_contact(contact: schemas.ContactCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return crud.create_contact(db, contact, owner_id=current_user.id)

@router.get("/", response_model=List[schemas.ContactOut])
def list_contacts(q: Optional[str] = Query(None, description="Query to search by name, lastname or email"),
                  upcoming: Optional[bool] = Query(False, description="If true, return contacts with birthdays in next 7 days"),
                  skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    owner_id = current_user.id
    if upcoming:
        results = crud.upcoming_birthdays(db, owner_id=owner_id, within_days=7)
        return results
    if q:
        return crud.search_contacts(db, owner_id=owner_id, q=q, skip=skip, limit=limit)
    return crud.get_contacts(db, owner_id=owner_id, skip=skip, limit=limit)

@router.get("/{contact_id}", response_model=schemas.ContactOut)
def get_contact(contact_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    c = crud.get_contact(db, contact_id, owner_id=current_user.id)
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return c

@router.put("/{contact_id}", response_model=schemas.ContactOut)
def replace_contact(contact_id: int, contact: schemas.ContactCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    existing = crud.get_contact(db, contact_id, owner_id=current_user.id)
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    # перевірка (якщо потрібно) на унікальний email в межах користувача можна додати
    return crud.update_contact(db, contact_id, owner_id=current_user.id, contact=schemas.ContactUpdate(**contact.dict()))

@router.patch("/{contact_id}", response_model=schemas.ContactOut)
def update_contact(contact_id: int, contact: schemas.ContactUpdate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    updated = crud.update_contact(db, contact_id, owner_id=current_user.id, contact=contact)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return updated

@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(contact_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    ok = crud.delete_contact(db, contact_id, owner_id=current_user.id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return None
