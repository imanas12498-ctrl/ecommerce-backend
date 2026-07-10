"""
Demo script - exercises the E-Commerce Backend API end-to-end
using FastAPI's TestClient (no need to run a live server).
Prints each request/response so the full workflow can be
captured as documentation/sample output.
"""

import json
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def show(title, response):
    print(f"\n--- {title} ---")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, default=str))


# 1. Create products
p1 = client.post("/products", json={
    "name": "Wireless Mouse", "description": "Ergonomic wireless mouse",
    "price": 799.0, "category": "Electronics", "stock": 50
})
show("Create Product: Wireless Mouse", p1)

p2 = client.post("/products", json={
    "name": "Mechanical Keyboard", "description": "RGB backlit keyboard",
    "price": 2499.0, "category": "Electronics", "stock": 30
})
show("Create Product: Mechanical Keyboard", p2)

# 2. List products
show("List All Products", client.get("/products"))

# 3. Create a user
user = client.post("/users", json={"name": "Anas Manuwar", "email": "anas@example.com"})
show("Create User", user)
user_id = user.json()["id"]

# 4. Add items to cart
show("Add Wireless Mouse to Cart",
     client.post(f"/users/{user_id}/cart", json={"product_id": p1.json()["id"], "quantity": 2}))
show("Add Mechanical Keyboard to Cart",
     client.post(f"/users/{user_id}/cart", json={"product_id": p2.json()["id"], "quantity": 1}))

# 5. View cart
show("View Cart", client.get(f"/users/{user_id}/cart"))

# 6. Place order
order = client.post(f"/users/{user_id}/orders")
show("Place Order", order)

# 7. Order history
show("Order History", client.get(f"/users/{user_id}/orders"))

# 8. Verify stock was deducted
show("Product Stock After Order", client.get(f"/products/{p1.json()['id']}"))
