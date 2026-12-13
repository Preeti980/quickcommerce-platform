from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginIn, RegisterIn, TokenOut, UserOut, VendorRegisterIn
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenOut, status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    return auth_service.register_customer(db, data)


@router.post("/register-vendor", response_model=TokenOut, status_code=201)
def register_vendor(data: VendorRegisterIn, db: Session = Depends(get_db)):
    return auth_service.register_vendor(db, data)


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    return auth_service.login(db, data)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
