import os
import json
import stripe
from fastapi import APIRouter, Request, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Payment
from dotenv import load_dotenv
from app.schemas import CheckoutRequest

load_dotenv()
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
router = APIRouter(tags=["Stripe"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/checkout/")
async def create_checkout_session(data: CheckoutRequest):
    try:
        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": "FastAPI Stripe Checkout",
                        },
                        "unit_amount": data.price * 100,
                    },
                    "quantity": 1,
                }
            ],
            metadata={
                "user_id": data.user_id,
                "email": data.email,
                "request_id": data.request_id
            },
            mode="payment",
            success_url=os.getenv("BASE_URL") + "/success/?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=os.getenv("BASE_URL") + "/cancel/",
            customer_email=data.email,
        )
        print("Checkout URL:", checkout_session.url)
        return {"checkout_url": checkout_session.url}

    except Exception as e:
        print("Stripe error:", str(e))
        raise HTTPException(status_code=500, detail="Stripe session creation failed")

@router.get("/success/")
async def payment_success(session_id: str = Query(...)):
    try:
        # Fetch session details
        session = stripe.checkout.Session.retrieve(session_id)
        customer = session.get("customer_details", {})
        amount_total = session.get("amount_total", 0) / 100  # convert cents to dollars
        currency = session.get("currency", "usd").upper()

        return {
            "message": "Payment successful!",
            "session_id": session_id,
            "amount": f"{amount_total} {currency}",
            "email": customer.get("email"),
            "name": customer.get("name"),
            "payment_status": session.get("payment_status"),
            "metadata": session.get("metadata"),
        }

    except Exception as e:
        print("Error fetching session:", str(e))
        raise HTTPException(status_code=400, detail="Invalid session ID")

import logging
@router.post("/webhook/")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
    sig_header = request.headers.get("stripe-signature")

    event = None

    try:
        if webhook_secret and sig_header:
            # Secure parsing in production
            event = stripe.Webhook.construct_event(
                payload=payload, sig_header=sig_header, secret=webhook_secret
            )
        else:
            # Direct parse (useful during testing with Stripe CLI or Swagger)
            event = json.loads(payload)
    except Exception as e:
        print("⚠️  Webhook error:", e)
        raise HTTPException(status_code=400, detail=str(e))

    print(f"✅ Received event: {event['type']}")

    if event["type"] == "checkout.session.completed":
        session_data = event["data"]["object"]

        # Check for duplicate entry
        existing = db.query(Payment).filter_by(session_id=session_data["id"]).first()
        if existing:
            return {"status": "already_saved"}

        payment = Payment(
            session_id=session_data["id"],
            email=session_data["customer_details"]["email"],
            name=session_data["customer_details"].get("name"),
            amount=session_data["amount_total"] / 100,
            currency=session_data["currency"],
            payment_status=session_data["payment_status"],
            user_id=session_data["metadata"].get("user_id"),
            request_id=session_data["metadata"].get("request_id")
        )
        db.add(payment)
        db.commit()

        print("✅ Payment saved successfully.")

    return {"status": "success"}

@router.get("/payments/")
def get_payments(db: Session = Depends(get_db)):
    return db.query(Payment).all()