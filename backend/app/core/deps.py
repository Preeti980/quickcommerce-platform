import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User, Vendor
from app.repositories import accounts

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)
) -> User:
    unauthorized = HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated", {"WWW-Authenticate": "Bearer"})
    if not creds:
        raise unauthorized
    try:
        payload = decode_token(creds.credentials)
        user = accounts.get_user(db, int(payload["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        raise unauthorized
    if not user:
        raise unauthorized
    return user


def require_role(*roles: str):
    """Role-based access control: Depends(require_role('admin'))."""

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "You do not have access to this resource")
        return user

    return checker


def get_current_vendor(user: User = Depends(require_role("vendor"))) -> Vendor:
    if not user.vendor:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Vendor profile not found")
    return user.vendor


def get_approved_vendor(vendor: Vendor = Depends(get_current_vendor)) -> Vendor:
    if vendor.status != "approved":
        raise HTTPException(status.HTTP_403_FORBIDDEN, f"Your vendor account is {vendor.status}; an admin must approve it first")
    return vendor
