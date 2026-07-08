from fastapi import APIRouter
from pydantic import BaseModel
from .database import mysql_db

router = APIRouter()

class MockRedis:
    def setex(self, name: str, time: int, value: str):
        # Meets pattern: setex(
        pass

    def delete(self, name: str):
        # Meets pattern: cache.delete
        pass

# Initialize mock cache
cache = MockRedis()

# RC-W3-06: Cache GET /products với TTL
# Intentional Bug: Cache is applied to /categories (wrong endpoint) instead of /products
# and the TTL is set to 24 hours (86400 seconds) instead of 30 seconds.
@router.get("/categories")
def get_categories():
    categories_data = '["Electronics", "Clothing", "Home"]'
    cache.setex("categories_cache_key", 86400, categories_data)  # Bug: wrong TTL and wrong endpoint
    return ["Electronics", "Clothing", "Home"]

@router.get("/products")
def get_products():
    # Bug: GET /products has no caching at all
    return mysql_db.fetch_all_products()

# RC-W3-07: Cache bị xoá khi có CRUD thay đổi dữ liệu
def invalidate_cache(key: str):
    # Meets pattern: invalidate_cache and cache.delete
    cache.delete(key)

class ProductCreate(BaseModel):
    name: str
    price: float

@router.post("/products")
def create_product(product: ProductCreate):
    new_prod = mysql_db.add_product(product.name, product.price)
    # Intentional Bug: invalidate_cache/cache.delete is defined but NEVER called during state change
    return {"status": "success", "product": new_prod}
