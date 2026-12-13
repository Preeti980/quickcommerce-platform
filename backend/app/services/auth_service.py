from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.enums import Role, VendorStatus
from app.models.user import User, Vendor
from app.repositories import accounts
from app.schemas.auth import LoginIn, RegisterIn, TokenOut, UserOut, VendorRegisterIn


def _token_for(user: User) -> TokenOut:
    return TokenOut(access_token=create_access_token(user.id, user.role), user=UserOut.model_validate(user))


def register_customer(db: Session, data: RegisterIn) -> TokenOut:
    email = data.email.lower()
    if accounts.get_user_by_email(db, email):
        raise ConflictError("Email is already registered")
    user = User(name=data.name.strip(), email=email, password_hash=hash_password(data.password), role=Role.customer.value)
    db.add(user)
    db.commit()
    return _token_for(user)


def register_vendor(db: Session, data: VendorRegisterIn) -> TokenOut:
    email = data.email.lower()
    if accounts.get_user_by_email(db, email):
        raise ConflictError("Email is already registered")
    user = User(name=data.name.strip(), email=email, password_hash=hash_password(data.password), role=Role.vendor.value)
    user.vendor = Vendor(
        shop_name=data.shop_name.strip(),
        status=VendorStatus.pending.value,  # admin must approve
        commission_rate=Decimal(str(settings.DEFAULT_COMMISSION_RATE)),
    )
    db.add(user)
    db.commit()
    return _token_for(user)


def login(db: Session, data: LoginIn) -> TokenOut:
    user = accounts.get_user_by_email(db, data.email)
    if not user or not verify_password(data.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")
    return _token_for(user)
