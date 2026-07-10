"""
E-Commerce Backend API (FastAPI)
-----------------------------------
A REST API for a basic e-commerce platform supporting:
  - Product catalog management (CRUD)
  - User registration
  - Shopping cart operations
  - Order placement & order history

Data is stored in-memory (dict-based "database") for simplicity and
easy grading/demo purposes — swap `db.py` for a real database
(PostgreSQL/SQLite via SQLAlchemy) in production.

Author  : Mohammad Anas Manuwar
Intern ID: CITS6880

Run with:
    uvicorn main:app --reload
Then visit http://127.0.0.1:8000/docs for interactive Swagger UI.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import itertools

app = FastAPI(
    title="E-Commerce Backend API",
    description="A REST API demonstrating product catalog, cart, and order management.",
    version="1.0.0",
)

# ---------------------------------------------------------------------
# In-memory "database"
# ---------------------------------------------------------------------
products_db = {}
users_db = {}
carts_db = {}        # user_id -> list of cart items
orders_db = {}

product_id_counter = itertools.count(1)
user_id_counter = itertools.count(1)
order_id_counter = itertools.count(1)


# ---------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------
class ProductIn(BaseModel):
    name: str
    description: str = ""
    price: float = Field(gt=0, description="Price must be greater than 0")
    category: str
    stock: int = Field(ge=0, default=0)


class ProductOut(ProductIn):
    id: int
    created_at: datetime


class UserIn(BaseModel):
    name: str
    email: str


class UserOut(UserIn):
    id: int
    created_at: datetime


class CartItemIn(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class CartItemOut(CartItemIn):
    product_name: str
    unit_price: float
    subtotal: float


class OrderOut(BaseModel):
    id: int
    user_id: int
    items: List[CartItemOut]
    total_amount: float
    status: str
    created_at: datetime


# ---------------------------------------------------------------------
# Root
# ---------------------------------------------------------------------
@app.get("/", tags=["Root"])
def read_root():
    """Health check / welcome endpoint."""
    return {"message": "Welcome to the E-Commerce Backend API. Visit /docs for API documentation."}


# ---------------------------------------------------------------------
# Product Endpoints (CRUD)
# ---------------------------------------------------------------------
@app.post("/products", response_model=ProductOut, status_code=status.HTTP_201_CREATED, tags=["Products"])
def create_product(product: ProductIn):
    """Create a new product in the catalog."""
    pid = next(product_id_counter)
    new_product = {**product.dict(), "id": pid, "created_at": datetime.now()}
    products_db[pid] = new_product
    return new_product


@app.get("/products", response_model=List[ProductOut], tags=["Products"])
def list_products(category: Optional[str] = None):
    """List all products, optionally filtered by category."""
    items = list(products_db.values())
    if category:
        items = [p for p in items if p["category"].lower() == category.lower()]
    return items


@app.get("/products/{product_id}", response_model=ProductOut, tags=["Products"])
def get_product(product_id: int):
    """Get a single product by ID."""
    product = products_db.get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.put("/products/{product_id}", response_model=ProductOut, tags=["Products"])
def update_product(product_id: int, updated: ProductIn):
    """Update an existing product."""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    products_db[product_id].update(updated.dict())
    return products_db[product_id]


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Products"])
def delete_product(product_id: int):
    """Delete a product from the catalog."""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    del products_db[product_id]


# ---------------------------------------------------------------------
# User Endpoints
# ---------------------------------------------------------------------
@app.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED, tags=["Users"])
def create_user(user: UserIn):
    """Register a new user."""
    uid = next(user_id_counter)
    new_user = {**user.dict(), "id": uid, "created_at": datetime.now()}
    users_db[uid] = new_user
    carts_db[uid] = []
    return new_user


@app.get("/users/{user_id}", response_model=UserOut, tags=["Users"])
def get_user(user_id: int):
    """Fetch a user's profile."""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ---------------------------------------------------------------------
# Cart Endpoints
# ---------------------------------------------------------------------
def _build_cart_item(item: CartItemIn) -> dict:
    """Helper: validate product exists/has stock, and build a full cart item."""
    product = products_db.get(item.product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
    if product["stock"] < item.quantity:
        raise HTTPException(status_code=400, detail=f"Insufficient stock for {product['name']}")
    return {
        "product_id": item.product_id,
        "quantity": item.quantity,
        "product_name": product["name"],
        "unit_price": product["price"],
        "subtotal": round(product["price"] * item.quantity, 2),
    }


@app.post("/users/{user_id}/cart", response_model=List[CartItemOut], tags=["Cart"])
def add_to_cart(user_id: int, item: CartItemIn):
    """Add an item to a user's shopping cart."""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    cart_item = _build_cart_item(item)
    carts_db[user_id].append(cart_item)
    return carts_db[user_id]


@app.get("/users/{user_id}/cart", response_model=List[CartItemOut], tags=["Cart"])
def view_cart(user_id: int):
    """View all items currently in a user's cart."""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return carts_db[user_id]


@app.delete("/users/{user_id}/cart", tags=["Cart"])
def clear_cart(user_id: int):
    """Empty a user's cart."""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    carts_db[user_id] = []
    return {"message": "Cart cleared"}


# ---------------------------------------------------------------------
# Order Endpoints
# ---------------------------------------------------------------------
@app.post("/users/{user_id}/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED, tags=["Orders"])
def place_order(user_id: int):
    """
    Place an order using the current contents of the user's cart.
    Deducts stock, creates the order record, and clears the cart.
    """
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    cart_items = carts_db.get(user_id, [])
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    # Deduct stock
    for item in cart_items:
        products_db[item["product_id"]]["stock"] -= item["quantity"]

    total = round(sum(i["subtotal"] for i in cart_items), 2)
    oid = next(order_id_counter)
    order = {
        "id": oid,
        "user_id": user_id,
        "items": cart_items,
        "total_amount": total,
        "status": "Confirmed",
        "created_at": datetime.now(),
    }
    orders_db[oid] = order
    carts_db[user_id] = []  # clear cart after order
    return order


@app.get("/users/{user_id}/orders", response_model=List[OrderOut], tags=["Orders"])
def order_history(user_id: int):
    """Get all past orders for a user."""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return [o for o in orders_db.values() if o["user_id"] == user_id]


@app.get("/orders/{order_id}", response_model=OrderOut, tags=["Orders"])
def get_order(order_id: int):
    """Get a specific order by ID."""
    order = orders_db.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
