"""Demo data: 1 admin, 1 customer, 2 approved vendors, 1 pending vendor, categories,
7 comparison products with mock prices, and 8 marketplace products.

Run:  python -m app.db.seed
"""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import Category, Inventory, Product, User, Vendor
from app.scrapers.mock import MockScraper
from app.scrapers.registry import MOCK_PLATFORMS
from app.services import pipeline_service

CATEGORIES = ["Dairy", "Staples", "Snacks", "Beverages", "Groceries"]

MARKETPLACE_PRODUCTS = {
    "vendor1@example.com": [
        ("Organic Basmati Rice 5kg", "Staples", 640, 40),
        ("Cold Pressed Mustard Oil 1L", "Staples", 210, 60),
        ("Farm Fresh Paneer 200g", "Dairy", 95, 25),
        ("Whole Wheat Atta 10kg", "Staples", 455, 30),
    ],
    "vendor2@example.com": [
        ("Masala Chai Blend 250g", "Beverages", 180, 80),
        ("Roasted Salted Cashews 200g", "Snacks", 260, 50),
        ("Filter Coffee Powder 500g", "Beverages", 340, 35),
        ("Multigrain Cookies 300g", "Snacks", 120, 100),
    ],
}


def _user(db: Session, name: str, email: str, password: str, role: str) -> User:
    user = User(name=name, email=email, password_hash=hash_password(password), role=role)
    db.add(user)
    db.flush()
    return user


def seed(db: Session) -> None:
    if db.scalar(select(User.id).limit(1)):
        print("Database already has data - skipping seed.")
        return

    _user(db, "Admin", settings.ADMIN_EMAIL, settings.ADMIN_PASSWORD, "admin")
    _user(db, "Demo Customer", "customer@example.com", "Customer@123", "customer")

    vendors = {}
    for email, shop, status in [
        ("vendor1@example.com", "Green Valley Grocers", "approved"),
        ("vendor2@example.com", "Daily Needs Mart", "approved"),
        ("pending@example.com", "New Shop (awaiting approval)", "pending"),
    ]:
        user = _user(db, shop, email, "Vendor@123", "vendor")
        vendor = Vendor(user_id=user.id, shop_name=shop, status=status, commission_rate=Decimal("0.10"))
        db.add(vendor)
        db.flush()
        vendors[email] = vendor

    categories = {}
    for name in CATEGORIES:
        cat = Category(name=name)
        db.add(cat)
        db.flush()
        categories[name] = cat

    for email, rows in MARKETPLACE_PRODUCTS.items():
        for name, cat, price, qty in rows:
            product = Product(
                vendor_id=vendors[email].id, category_id=categories[cat].id, name=name,
                brand=name.split()[0], price=Decimal(price), is_active=True,
                image_url="https://placehold.co/400x400?text=" + name.replace(" ", "+"),
                description=f"{name} sold by {vendors[email].shop_name}.",
            )
            product.inventory = Inventory(quantity=qty)
            db.add(product)

    # Price-comparison catalogue, filled through the same pipeline the scheduler uses.
    stats = pipeline_service.run_scrapers(db, [MockScraper(p) for p in MOCK_PLATFORMS], "")
    db.commit()
    print(f"Seeded. Comparison prices saved: {stats['prices_saved']}")
    print(f"  admin     : {settings.ADMIN_EMAIL} / {settings.ADMIN_PASSWORD}")
    print("  customer  : customer@example.com / Customer@123")
    print("  vendors   : vendor1@example.com, vendor2@example.com, pending@example.com / Vendor@123")


if __name__ == "__main__":
    Base.metadata.create_all(engine) if settings.AUTO_CREATE_TABLES else None
    with SessionLocal() as session:
        seed(session)
