from typing import Optional
import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from pathlib import Path
from database import get_db

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')
from emergentintegrations.payments.stripe.checkout import (
    StripeCheckout,
    CheckoutSessionRequest,
    CheckoutSessionResponse,
    CheckoutStatusResponse
)


class PaymentService:
    def __init__(self):
        self.stripe_key = os.getenv("STRIPE_API_KEY")
        if not self.stripe_key:
            raise ValueError("STRIPE_API_KEY not found in environment")
    
    async def create_checkout_session(
        self,
        appointment_id: str,
        amount: float,
        user_id: str,
        base_url: str
    ) -> CheckoutSessionResponse:
        db = get_db()
        
        # Initialize Stripe
        webhook_url = f"{base_url}/api/payments/webhook/stripe"
        stripe_checkout = StripeCheckout(
            api_key=self.stripe_key,
            webhook_url=webhook_url
        )
        
        # Create checkout session
        success_url = f"{base_url}/payment/success?session_id={{CHECKOUT_SESSION_ID}}"
        cancel_url = f"{base_url}/payment/cancel"
        
        request = CheckoutSessionRequest(
            amount=amount,
            currency="usd",
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={
                "appointmentId": appointment_id,
                "userId": user_id
            }
        )
        
        session = await stripe_checkout.create_checkout_session(request)
        
        # Store payment transaction
        await db.payment_transactions.insert_one({
            "appointmentId": appointment_id,
            "userId": user_id,
            "sessionId": session.session_id,
            "amount": amount,
            "currency": "usd",
            "status": "pending",
            "paymentStatus": "pending",
            "createdAt": datetime.now(timezone.utc)
        })
        
        return session
    
    async def get_checkout_status(self, session_id: str) -> CheckoutStatusResponse:
        webhook_url = "placeholder"  # Not needed for status check
        stripe_checkout = StripeCheckout(
            api_key=self.stripe_key,
            webhook_url=webhook_url
        )
        
        status = await stripe_checkout.get_checkout_status(session_id)
        
        # Update payment transaction
        db = get_db()
        await db.payment_transactions.update_one(
            {"sessionId": session_id},
            {"$set": {
                "status": status.status,
                "paymentStatus": status.payment_status,
                "updatedAt": datetime.now(timezone.utc)
            }}
        )
        
        return status
    
    async def handle_webhook(self, body: bytes, signature: str) -> dict:
        webhook_url = "placeholder"
        stripe_checkout = StripeCheckout(
            api_key=self.stripe_key,
            webhook_url=webhook_url
        )
        
        event = await stripe_checkout.handle_webhook(body, signature)
        
        db = get_db()
        
        # Log webhook
        await db.webhook_logs.insert_one({
            "provider": "stripe",
            "eventType": event.event_type,
            "eventId": event.event_id,
            "sessionId": event.session_id,
            "paymentStatus": event.payment_status,
            "metadata": event.metadata,
            "createdAt": datetime.now(timezone.utc)
        })
        
        # Update appointment if paid
        if event.payment_status == "paid" and event.metadata:
            appointment_id = event.metadata.get("appointmentId")
            if appointment_id:
                # Check if already processed
                existing = await db.appointments.find_one(
                    {"id": appointment_id, "paymentStatus": "paid"}
                )
                if not existing:
                    await db.appointments.update_one(
                        {"id": appointment_id},
                        {"$set": {
                            "paymentStatus": "paid",
                            "providerPaymentRef": event.session_id
                        }}
                    )
        
        return event.dict()


payment_service = PaymentService()
