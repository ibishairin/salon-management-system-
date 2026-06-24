from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas, auth
from ..deps import get_db, get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=schemas.UserOut)
def get_profile(user=Depends(get_current_user)):
    return user


@router.put("/me", response_model=schemas.UserOut)
def update_profile(payload: schemas.UserUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    user_db = db.query(models.User).filter(models.User.id == user.id).first()
    if not user_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    data = payload.dict(exclude_unset=True)
    if "email" in data:
        # ensure uniqueness
        existing = db.query(models.User).filter(models.User.email == data["email"], models.User.id != user.id).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already in use")
    if "phone" in data:
        existing = db.query(models.User).filter(models.User.phone == data["phone"], models.User.id != user.id).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Phone already in use")
    for k, v in data.items():
        setattr(user_db, k, v)
    db.commit()
    db.refresh(user_db)
    return user_db


@router.get("/", response_model=List[schemas.UserOut])
def list_users(db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    users = db.query(models.User).all()
    return users


@router.put("/{user_id}/role")
def update_role(user_id: int, role: schemas.RoleUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    user_db = db.query(models.User).filter(models.User.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if role.role not in ("admin", "stylist", "customer"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role")
    user_db.role = role.role
    db.commit()
    db.refresh(user_db)
    return {"message": "Role updated", "user": user_db}
