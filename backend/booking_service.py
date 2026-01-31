from datetime import datetime, timedelta
from typing import Optional
import uuid
from zoneinfo import ZoneInfo
from database import get_db
from models import AppointmentStatus, PaymentStatus
import os

TIMEZONE = os.getenv("TIMEZONE", "Europe/Istanbul")


class BookingService:
    def __init__(self):
        self.tz = ZoneInfo(TIMEZONE)
    
    async def create_slot_hold(
        self,
        user_id: str,
        staff_id: str,
        start_datetime: datetime,
        end_datetime: datetime
    ) -> Optional[str]:
        db = get_db()
        
        # Check for overlaps
        overlapping = await db.slot_holds.find_one({
            "staffId": staff_id,
            "startDateTime": {"$lt": end_datetime},
            "endDateTime": {"$gt": start_datetime},
            "expiresAt": {"$gt": datetime.now(self.tz)}
        })
        
        if overlapping:
            return None
        
        # Check appointments
        overlapping_appt = await db.appointments.find_one({
            "staffId": staff_id,
            "startDateTime": {"$lt": end_datetime},
            "endDateTime": {"$gt": start_datetime},
            "status": {"$in": ["pending", "approved"]}
        })
        
        if overlapping_appt:
            return None
        
        # Create hold
        hold_id = str(uuid.uuid4())
        expires_at = datetime.now(self.tz) + timedelta(minutes=10)
        
        await db.slot_holds.insert_one({
            "id": hold_id,
            "userId": user_id,
            "staffId": staff_id,
            "startDateTime": start_datetime,
            "endDateTime": end_datetime,
            "expiresAt": expires_at,
            "createdAt": datetime.now(self.tz)
        })
        
        return hold_id
    
    async def release_hold(self, hold_id: str):
        db = get_db()
        await db.slot_holds.delete_one({"id": hold_id})
    
    async def validate_coupon(
        self,
        code: str,
        user_id: str,
        service_id: str,
        staff_id: Optional[str],
        amount: float
    ) -> dict:
        db = get_db()
        
        # Get coupon
        coupon = await db.coupons.find_one({"code": code, "isActive": True}, {"_id": 0})
        if not coupon:
            return {"valid": False, "discountAmount": 0, "message": "Invalid coupon code"}
        
        # Check time window
        now = datetime.now(self.tz)
        if coupon.get("startAt") and now < coupon["startAt"]:
            return {"valid": False, "discountAmount": 0, "message": "Coupon not yet valid"}
        if coupon.get("endAt") and now > coupon["endAt"]:
            return {"valid": False, "discountAmount": 0, "message": "Coupon expired"}
        
        # Check min amount
        if amount < coupon.get("minAmount", 0):
            return {"valid": False, "discountAmount": 0, "message": f"Minimum amount ${coupon.get('minAmount')} required"}
        
        # Check service constraints
        if coupon.get("allowedServiceIds") and service_id not in coupon["allowedServiceIds"]:
            return {"valid": False, "discountAmount": 0, "message": "Coupon not valid for this service"}
        
        # Check staff constraints
        if staff_id and coupon.get("allowedStaffIds") and staff_id not in coupon["allowedStaffIds"]:
            return {"valid": False, "discountAmount": 0, "message": "Coupon not valid for this staff"}
        
        # Check usage limits
        usage_count = await db.coupon_redemptions.count_documents({"couponId": coupon["id"]})
        if coupon.get("usageLimitTotal") and usage_count >= coupon["usageLimitTotal"]:
            return {"valid": False, "discountAmount": 0, "message": "Coupon usage limit reached"}
        
        user_usage = await db.coupon_redemptions.count_documents({
            "couponId": coupon["id"],
            "userId": user_id
        })
        if user_usage >= coupon.get("usageLimitPerUser", 1):
            return {"valid": False, "discountAmount": 0, "message": "You've already used this coupon"}
        
        # Check first booking only
        if coupon.get("firstBookingOnly"):
            prev_bookings = await db.appointments.count_documents({"customerId": user_id})
            if prev_bookings > 0:
                return {"valid": False, "discountAmount": 0, "message": "Coupon valid for first booking only"}
        
        # Calculate discount
        if coupon["type"] == "percent":
            discount = amount * (coupon["value"] / 100)
        else:
            discount = coupon["value"]
        
        discount = min(discount, amount)
        
        return {"valid": True, "discountAmount": discount, "message": "Coupon applied"}
    
    async def create_appointment(
        self,
        user_id: str,
        service_id: str,
        staff_id: Optional[str],
        start_datetime: datetime,
        note_customer: str,
        coupon_code: Optional[str],
        loyalty_points_used: int,
        hold_id: Optional[str] = None
    ) -> dict:
        db = get_db()
        
        # Get user
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            return {"success": False, "message": "User not found"}
        
        # Get service
        service = await db.services.find_one({"id": service_id}, {"_id": 0})
        if not service:
            return {"success": False, "message": "Service not found"}
        
        # Auto-assign staff if needed
        if not staff_id:
            staff = await db.staff.find_one({
                "isActive": True,
                "specialties": service_id
            }, {"_id": 0})
            if not staff:
                return {"success": False, "message": "No available staff"}
            staff_id = staff["id"]
        else:
            staff = await db.staff.find_one({"id": staff_id}, {"_id": 0})
        
        # Calculate times
        settings = await db.business_settings.find_one({}, {"_id": 0})
        buffer_min = settings.get("bufferMin", 10) if settings else 10
        end_datetime = start_datetime + timedelta(minutes=service["durationMin"] + buffer_min)
        
        # Check for conflicts (double-booking prevention)
        conflict = await db.appointments.find_one({
            "staffId": staff_id,
            "startDateTime": {"$lt": end_datetime},
            "endDateTime": {"$gt": start_datetime},
            "status": {"$in": ["pending", "approved"]}
        })
        
        if conflict:
            return {"success": False, "message": "Time slot no longer available"}
        
        # Calculate pricing
        base_price = service["price"]
        discount_amount = 0
        loyalty_discount = 0
        
        # Apply coupon
        if coupon_code:
            validation = await self.validate_coupon(
                coupon_code, user_id, service_id, staff_id, base_price
            )
            if validation["valid"]:
                discount_amount = validation["discountAmount"]
        
        # Apply loyalty points
        if loyalty_points_used > 0:
            # Get loyalty balance
            ledger = await db.loyalty_ledger.aggregate([
                {"$match": {"userId": user_id}},
                {"$group": {"_id": None, "balance": {"$sum": "$delta"}}}
            ]).to_list(1)
            
            balance = ledger[0]["balance"] if ledger else 0
            
            if loyalty_points_used > balance:
                loyalty_points_used = balance
            
            # Calculate discount (1 point = $0.01)
            loyalty_discount = loyalty_points_used * 0.01
        
        final_amount = max(0, base_price - discount_amount - loyalty_discount)
        
        # Create appointment
        appointment_id = str(uuid.uuid4())
        auto_approve = settings.get("autoApprove", False) if settings else False
        
        appointment = {
            "id": appointment_id,
            "customerId": user_id,
            "customerName": user["name"],
            "serviceId": service_id,
            "serviceName": service["name"],
            "staffId": staff_id,
            "staffName": staff["displayName"],
            "startDateTime": start_datetime,
            "endDateTime": end_datetime,
            "status": "approved" if auto_approve else "pending",
            "noteCustomer": note_customer,
            "noteAdmin": "",
            "priceSnapshot": service["price"],
            "durationSnapshot": service["durationMin"],
            "couponCodeApplied": coupon_code,
            "discountAmount": discount_amount,
            "loyaltyPointsUsed": loyalty_points_used,
            "loyaltyDiscountAmount": loyalty_discount,
            "paymentStatus": "none" if final_amount == 0 else "pending",
            "providerPaymentRef": None,
            "createdAt": datetime.now(self.tz),
            "updatedAt": datetime.now(self.tz)
        }
        
        await db.appointments.insert_one(appointment)
        
        # Record coupon usage
        if coupon_code and discount_amount > 0:
            coupon = await db.coupons.find_one({"code": coupon_code}, {"_id": 0})
            if coupon:
                await db.coupon_redemptions.insert_one({
                    "id": str(uuid.uuid4()),
                    "couponId": coupon["id"],
                    "userId": user_id,
                    "appointmentId": appointment_id,
                    "discountApplied": discount_amount,
                    "redeemedAt": datetime.now(self.tz)
                })
        
        # Deduct loyalty points
        if loyalty_points_used > 0:
            await db.loyalty_ledger.insert_one({
                "id": str(uuid.uuid4()),
                "userId": user_id,
                "delta": -loyalty_points_used,
                "reason": "redeemed",
                "appointmentId": appointment_id,
                "createdAt": datetime.now(self.tz)
            })
        
        # Release hold
        if hold_id:
            await self.release_hold(hold_id)
        
        return {
            "success": True,
            "appointmentId": appointment_id,
            "finalAmount": final_amount,
            "requiresPayment": final_amount > 0
        }


booking_service = BookingService()
