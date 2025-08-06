# 💳 FastAPI + Stripe Checkout Integration

A complete backend integration using **FastAPI** and **Stripe** for handling payment checkout sessions, Stripe webhooks, and payment data storage in a PostgreSQL database using SQLAlchemy.

## 📦 Features

- Create Stripe Checkout sessions dynamically (email, price)
- Handle `checkout.session.completed` webhooks
- Store payment data in the database (email, amount, status, etc.)
- Environment-based configuration
- API documentation via Swagger UI (`/docs`)
- Fully asynchronous using `async def` and `httpx`

---

## 🏗️ Project Structure

```
.
├── app/
│   ├── main.py                # FastAPI entry point
│   ├── models.py              # SQLAlchemy ORM models
│   ├── database.py            # DB setup (SQLAlchemy + PostgreSQL)
│   ├── schemas.py             # DB schemas
│   ├── routes.py              # API routes: /checkout, /webhook
│   └── config.py              # Environment config loading
├── .env                       # Environment variables
├── requirements.txt
└── README.md

````

---

## ⚙️ Setup Instructions

### 1. 📥 Clone the Repository

```bash
git clone https://github.com/Abdul-Ikram/fastapi-stripe-checkout.git
cd fastapi-stripe-checkout
````

---

### 2. 🐍 Create Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # For Windows: .venv\Scripts\activate
```

---

### 3. 📦 Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4. 🔐 Set Environment Variables

Create a `.env` file at the root of the project:

```ini
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
BASE_URL=http://localhost:8000
```

> ✅ Note: Replace the placeholders with your actual credentials.

---

### 5. 🛠️ Apply Migrations (if using Alembic or manually create tables)

If using `models.py` and manual DB creation:

```python
# in a Python shell
from app.database import Base, engine
from app import models

Base.metadata.create_all(bind=engine)
```

---

### 6. 🚀 Run the Server

```bash
uvicorn app.main:app --reload
```

* API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 💳 Stripe Webhook Setup

1. **Start your FastAPI server locally**.
2. **Forward webhook with Stripe CLI**:

```bash
stripe listen --forward-to localhost:8000/webhook/
```

3. Copy the webhook signing secret (`whsec_...`) and put it in your `.env`.

---

## 🧪 API Endpoints

### Create Checkout Session

```
GET /checkout/?email=test@example.com&price=10
```

* Returns a Stripe checkout URL.

### Webhook Receiver

```
POST /webhook/
```

* Called by Stripe on `checkout.session.completed`
* Stores the payment info in the database

---

## 🧾 Database Fields Stored

* `session_id`
* `email`
* `name`
* `amount`
* `currency`
* `payment_status`
* `user_id` (from metadata)
* `request_id` (from metadata)

---

## 🛡️ Security Considerations

* All secrets stored in `.env` (never commit this file!)
* Signature verified on incoming Stripe webhook events
* Prevents duplicate payment records

---