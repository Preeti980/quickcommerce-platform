from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User, Vendor


def get_user(db: Session, user_id: int) -> Optional[User]:
    return db.get(User, user_id)


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.scalar(select(User).where(User.email == email.lower()))


def list_vendors(db: Session, status: Optional[str] = None) -> list[Vendor]:
    stmt = select(Vendor).order_by(Vendor.id.desc())
    if status:
        stmt = stmt.where(Vendor.status == status)
    return list(db.scalars(stmt))


def get_vendor(db: Session, vendor_id: int) -> Optional[Vendor]:
    return db.get(Vendor, vendor_id)
