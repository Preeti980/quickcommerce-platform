# Import every model so Base.metadata knows all tables.
from app.models.catalog import Category, Inventory, Platform, Product, ProductPrice  # noqa: F401
from app.models.order import Commission, Order, OrderItem, Payment  # noqa: F401
from app.models.user import User, Vendor  # noqa: F401
