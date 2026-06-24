from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import schemas, models, auth
from ..deps import get_db
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserOut)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    # basic validation
    existing = db.query(models.User).filter((models.User.email == user_in.email) | (models.User.phone == user_in.phone)).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    hashed = auth.get_password_hash(user_in.password)
    user = models.User(name=user_in.name, email=user_in.email, phone=user_in.phone, password=hashed, role=user_in.role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # OAuth2PasswordRequestForm uses 'username' for email/phone
    identifier = form_data.username
    user = db.query(models.User).filter((models.User.email == identifier) | (models.User.phone == identifier)).first()
    if not user or not auth.verify_password(form_data.password, user.password):
        raise HTTPException(status_code=400, detail="Incorrect credentials")
    token = auth.create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}
