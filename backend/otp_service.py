import random
import string
from datetime import datetime, timedelta, timezone
from typing import Optional
import os
from database import get_db


class OTPService:
    def __init__(self):
        self.twilio_available = bool(
            os.getenv("TWILIO_ACCOUNT_SID") and 
            os.getenv("TWILIO_AUTH_TOKEN") and 
            os.getenv("TWILIO_PHONE_NUMBER")
        )
        if self.twilio_available:
            try:
                from twilio.rest import Client
                self.client = Client(
                    os.getenv("TWILIO_ACCOUNT_SID"),
                    os.getenv("TWILIO_AUTH_TOKEN")
                )
                self.from_number = os.getenv("TWILIO_PHONE_NUMBER")
            except Exception as e:
                print(f"Twilio initialization failed: {e}")
                self.twilio_available = False
    
    def generate_code(self) -> str:
        return ''.join(random.choices(string.digits, k=6))
    
    async def send_otp(self, phone: str) -> dict:
        db = get_db()
        
        # Rate limiting: check last request
        recent = await db.otp_codes.find_one({
            "phone": phone,
            "createdAt": {"$gte": datetime.now(timezone.utc) - timedelta(minutes=1)}
        })
        if recent:
            return {"success": False, "message": "Please wait before requesting another OTP"}
        
        # Generate OTP
        code = self.generate_code()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)
        
        # Store OTP
        await db.otp_codes.insert_one({
            "phone": phone,
            "code": code,
            "expiresAt": expires_at,
            "verified": False,
            "attempts": 0,
            "createdAt": datetime.now(timezone.utc)
        })
        
        # Send SMS if Twilio available
        if self.twilio_available:
            try:
                message = self.client.messages.create(
                    body=f"Your verification code is: {code}",
                    from_=self.from_number,
                    to=phone
                )
                return {"success": True, "message": "OTP sent", "sid": message.sid}
            except Exception as e:
                print(f"Failed to send OTP via Twilio: {e}")
                return {"success": True, "message": f"OTP: {code} (Twilio not configured)", "code": code}
        else:
            # For testing without Twilio
            return {"success": True, "message": f"OTP: {code} (SMS not configured)", "code": code}
    
    async def verify_otp(self, phone: str, code: str) -> bool:
        db = get_db()
        
        otp_record = await db.otp_codes.find_one({
            "phone": phone,
            "code": code,
            "verified": False,
            "expiresAt": {"$gt": datetime.now(timezone.utc)}
        })
        
        if not otp_record:
            # Increment attempts
            await db.otp_codes.update_one(
                {"phone": phone, "verified": False},
                {"$inc": {"attempts": 1}}
            )
            return False
        
        # Mark as verified
        await db.otp_codes.update_one(
            {"_id": otp_record["_id"]},
            {"$set": {"verified": True}}
        )
        
        return True


otp_service = OTPService()
