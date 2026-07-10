# E-Commerce Backend (FastAPI)

| Field | Detail |
|---|---|
| **Intern ID** | CITS6880 |
| **Full Name** | Mohammad Anas Manuwar |
| **No. of Weeks** | 4 |
| **Project Name** | E-Commerce Backend (FastAPI) |
| **Project Scope** | A RESTful backend API for an e-commerce platform built with FastAPI, covering product catalog CRUD, user registration, shopping cart management, and order placement with automatic stock deduction. Demonstrates real-world REST API design, request validation with Pydantic, and auto-generated API documentation. |

## 📌 Features
- **Products**: Create, list (with category filter), retrieve, update, delete
- **Users**: Register and fetch user profiles
- **Cart**: Add items, view cart, clear cart — with stock validation
- **Orders**: Place an order from the current cart (deducts stock, clears cart), view order history, fetch a single order
- Full request/response validation via Pydantic models
- Auto-generated interactive API docs (Swagger UI & ReDoc)

## 🛠️ Tech Stack
- Python 3
- **FastAPI** — web framework
- **Pydantic** — data validation
- **Uvicorn** — ASGI server
- In-memory data store (easily swappable for SQLAlchemy + SQLite/PostgreSQL)

## 📂 Project Structure
```
04-ecommerce-backend/
├── main.py             # FastAPI app: models, routes for products/users/cart/orders
├── demo.py             # End-to-end demo using FastAPI's TestClient
├── sample_output.txt   # Captured output of the full demo workflow
├── requirements.txt
└── README.md
```

## ▶️ How to Run

Install dependencies:
```bash
pip install -r requirements.txt
```

Start the live server:
```bash
uvicorn main:app --reload
```
Then open **http://127.0.0.1:8000/docs** for interactive Swagger UI where you can
try every endpoint directly in the browser.

Run the automated end-to-end demo (no server needed):
```bash
python3 demo.py
```

## 📖 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| POST | `/products` | Create a product |
| GET | `/products` | List products (optional `?category=`) |
| GET | `/products/{id}` | Get a product |
| PUT | `/products/{id}` | Update a product |
| DELETE | `/products/{id}` | Delete a product |
| POST | `/users` | Register a user |
| GET | `/users/{id}` | Get a user |
| POST | `/users/{id}/cart` | Add item to cart |
| GET | `/users/{id}/cart` | View cart |
| DELETE | `/users/{id}/cart` | Clear cart |
| POST | `/users/{id}/orders` | Place an order from cart |
| GET | `/users/{id}/orders` | Order history |
| GET | `/orders/{id}` | Get a specific order |

## 🧪 Sample Output
Excerpt from `sample_output.txt` (full end-to-end run: create products → register user →
add to cart → place order → verify stock deducted):
```
--- Place Order ---
Status: 201
{
  "id": 1,
  "user_id": 1,
  "total_amount": 4097.0,
  "status": "Confirmed",
  ...
}

--- Product Stock After Order ---
Status: 200
{
  "name": "Wireless Mouse",
  "stock": 48,   <- deducted from 50 after ordering 2
  ...
}
```

## 🚀 Possible Extensions
- Replace in-memory store with SQLAlchemy + PostgreSQL/SQLite
- Add JWT-based authentication and role-based access (admin vs customer)
- Add payment gateway integration (Stripe/Razorpay sandbox)
- Add pagination and search on the product listing endpoint
