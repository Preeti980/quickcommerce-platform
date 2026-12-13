from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import require_role
from app.db.session import get_db
from app.models.user import User
from app.repositories import orders as repo
from app.schemas.order import CheckoutIn, OrderOut
from app.services import order_service

router = APIRouter(prefix="/orders", tags=["customer orders"])


@router.post("", response_model=OrderOut, status_code=201)
def place_order(data: CheckoutIn, db: Session = Depends(get_db), user: User = Depends(require_role("customer"))):
    return order_service.checkout(db, user, data)


@router.get("", response_model=list[OrderOut])
def my_orders(db: Session = Depends(get_db), user: User = Depends(require_role("customer"))):
    return [order_service.to_order_out(o) for o in repo.list_orders(db, customer_id=user.id)]


@router.get("/{order_id}", response_model=OrderOut)
def my_order(order_id: int, db: Session = Depends(get_db), user: User = Depends(require_role("customer"))):
    return order_service.get_my_order(db, user, order_id)
