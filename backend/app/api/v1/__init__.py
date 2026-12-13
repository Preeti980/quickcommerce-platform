from fastapi import APIRouter

from app.api.v1 import admin, auth, catalog, compare, orders, vendor

api_router = APIRouter(prefix="/api/v1")
for module in (auth, compare, catalog, orders, vendor, admin):
    api_router.include_router(module.router)
