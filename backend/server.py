from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import uuid
from typing import List, Optional

from database import connect_db, close_db, get_db
from models import *
from auth import (
    hash_password, verify_password, create_access_token,
    get_current_user, get_admin_user, get_optional_user
)
from otp_service import otp_service
from notification_service import notification_service
from payment_service import payment_service
from availability_service import availability_service
from booking_service import booking_service
from calendar_service import calendar_service

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

TIMEZONE = os.getenv("TIMEZONE", "Europe/Istanbul")
tz = ZoneInfo(TIMEZONE)

# Create the main app
app = FastAPI(title="Salon Booking API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Health check endpoint (outside /api prefix)
@app.get("/api/health")
async def health_check():
    """Health check endpoint for Docker and monitoring"""
    return {"ok": True, "status": "healthy"}


@app.on_event("startup")
async def startup_db():
    await connect_db()
    # Initialize default settings
    db = get_db()
    settings = await db.business_settings.find_one({})
    if not settings:
        await db.business_settings.insert_one({
            "timezone": TIMEZONE,
            "autoApprove": False,
            "cancelWindowHours": 24,
            "bufferMin": 10,
            "slotStepMin": 15,
            "loyaltyEarnRate": 0.05,
            "loyaltyRedemptionRate": 0.01,
            "loyaltyMaxRedemptionPercent": 50
        })
    
    # Create default working hours if none exist
    hours_count = await db.working_hours.count_documents({})
    if hours_count == 0:
        default_hours = [
            {"id": str(uuid.uuid4()), "dayOfWeek": 0, "startTime": "09:00", "endTime": "18:00", "breaks": [], "isClosed": False},
            {"id": str(uuid.uuid4()), "dayOfWeek": 1, "startTime": "09:00", "endTime": "18:00", "breaks": [{"startTime": "12:00", "endTime": "13:00"}], "isClosed": False},
            {"id": str(uuid.uuid4()), "dayOfWeek": 2, "startTime": "09:00", "endTime": "18:00", "breaks": [{"startTime": "12:00", "endTime": "13:00"}], "isClosed": False},
            {"id": str(uuid.uuid4()), "dayOfWeek": 3, "startTime": "09:00", "endTime": "18:00", "breaks": [{"startTime": "12:00", "endTime": "13:00"}], "isClosed": False},
            {"id": str(uuid.uuid4()), "dayOfWeek": 4, "startTime": "09:00", "endTime": "18:00", "breaks": [{"startTime": "12:00", "endTime": "13:00"}], "isClosed": False},
            {"id": str(uuid.uuid4()), "dayOfWeek": 5, "startTime": "09:00", "endTime": "18:00", "breaks": [{"startTime": "12:00", "endTime": "13:00"}], "isClosed": False},
            {"id": str(uuid.uuid4()), "dayOfWeek": 6, "startTime": "10:00", "endTime": "16:00", "breaks": [], "isClosed": False},
        ]
        await db.working_hours.insert_many(default_hours)
    
    # Check for admin user
    admin = await db.users.find_one({"role": "admin"})
    if not admin:
        admin_id = str(uuid.uuid4())
        await db.users.insert_one({
            "id": admin_id,
            "name": "Admin",
            "email": "admin@salon.com",
            "phone": None,
            "passwordHash": hash_password("admin123"),
            "role": "admin",
            "isActive": True,
            "createdAt": datetime.now(tz),
            "updatedAt": datetime.now(tz),
            "lastLogin": None
        })
        print("✅ Default admin created: admin@salon.com / admin123")


@app.on_event("shutdown")
async def shutdown_db():
    await close_db()


# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register")
async def register(user_data: UserCreate):
    db = get_db()
    
    # Check if email or phone exists
    if user_data.email:
        existing = await db.users.find_one({"email": user_data.email})
        if existing:
            raise HTTPException(400, "Email already registered")
    
    if user_data.phone:
        existing = await db.users.find_one({"phone": user_data.phone})
        if existing:
            raise HTTPException(400, "Phone already registered")
    
    # Create user
    user_id = str(uuid.uuid4())
    password_hash = hash_password(user_data.password) if user_data.password else None
    
    user = {
        "id": user_id,
        "name": user_data.name,
        "email": user_data.email,
        "phone": user_data.phone,
        "passwordHash": password_hash,
        "role": "customer",
        "isActive": True,
        "createdAt": datetime.now(tz),
        "updatedAt": datetime.now(tz),
        "lastLogin": None
    }
    
    await db.users.insert_one(user)
    
    # Create auth identity
    provider = "email" if user_data.email else "phone"
    await db.auth_identities.insert_one({
        "id": str(uuid.uuid4()),
        "userId": user_id,
        "provider": provider,
        "providerUserId": user_data.email or user_data.phone,
        "email": user_data.email,
        "phone": user_data.phone,
        "verified": False,
        "createdAt": datetime.now(tz)
    })
    
    # Create token
    token = create_access_token({"sub": user_id, "role": "customer"})
    
    return {
        "token": token,
        "user": {
            "id": user_id,
            "name": user_data.name,
            "email": user_data.email,
            "phone": user_data.phone,
            "role": "customer"
        }
    }


@api_router.post("/auth/login")
async def login(login_data: LoginRequest):
    db = get_db()
    
    # Find user
    query = {}
    if login_data.email:
        query["email"] = login_data.email
    elif login_data.phone:
        query["phone"] = login_data.phone
    else:
        raise HTTPException(400, "Email or phone required")
    
    user = await db.users.find_one(query, {"_id": 0})
    if not user:
        raise HTTPException(401, "Invalid credentials")
    
    # Verify password
    if not user.get("passwordHash"):
        raise HTTPException(401, "Password not set for this account")
    
    if not verify_password(login_data.password, user["passwordHash"]):
        raise HTTPException(401, "Invalid credentials")
    
    # Update last login
    await db.users.update_one(
        {"id": user["id"]},
        {"$set": {"lastLogin": datetime.now(tz)}}
    )
    
    # Create token
    token = create_access_token({"sub": user["id"], "role": user["role"]})
    
    return {
        "token": token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user.get("email"),
            "phone": user.get("phone"),
            "role": user["role"]
        }
    }


@api_router.post("/auth/otp/request")
async def request_otp(otp_req: OTPRequest):
    result = await otp_service.send_otp(otp_req.phone)
    return result


@api_router.post("/auth/otp/verify")
async def verify_otp(otp_verify: OTPVerify):
    db = get_db()
    
    # Verify OTP
    valid = await otp_service.verify_otp(otp_verify.phone, otp_verify.code)
    if not valid:
        raise HTTPException(400, "Invalid or expired OTP")
    
    # Find or create user
    user = await db.users.find_one({"phone": otp_verify.phone}, {"_id": 0})
    
    if not user:
        # Create new user
        user_id = str(uuid.uuid4())
        user = {
            "id": user_id,
            "name": f"User {otp_verify.phone[-4:]}",
            "email": None,
            "phone": otp_verify.phone,
            "passwordHash": None,
            "role": "customer",
            "isActive": True,
            "createdAt": datetime.now(tz),
            "updatedAt": datetime.now(tz),
            "lastLogin": datetime.now(tz)
        }
        await db.users.insert_one(user)
        
        # Create auth identity
        await db.auth_identities.insert_one({
            "id": str(uuid.uuid4()),
            "userId": user_id,
            "provider": "phone",
            "providerUserId": otp_verify.phone,
            "phone": otp_verify.phone,
            "verified": True,
            "createdAt": datetime.now(tz)
        })
    else:
        # Update last login
        await db.users.update_one(
            {"id": user["id"]},
            {"$set": {"lastLogin": datetime.now(tz)}}
        )
    
    # Create token
    token = create_access_token({"sub": user["id"], "role": user["role"]})
    
    return {
        "token": token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user.get("email"),
            "phone": user.get("phone"),
            "role": user["role"]
        }
    }


@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    db = get_db()
    user = await db.users.find_one({"id": current_user["sub"]}, {"_id": 0, "passwordHash": 0})
    if not user:
        raise HTTPException(404, "User not found")
    return user


# ==================== PUBLIC ROUTES ====================

@api_router.get("/services", response_model=List[ServiceResponse])
async def get_services():
    db = get_db()
    services = await db.services.find({"isActive": True}, {"_id": 0}).to_list(1000)
    return services


@api_router.get("/staff", response_model=List[StaffResponse])
async def get_staff():
    db = get_db()
    staff = await db.staff.find({"isActive": True}, {"_id": 0}).to_list(1000)
    return staff


@api_router.get("/availability")
async def get_availability(
    date: str,
    serviceId: str,
    staffId: Optional[str] = None
):
    # Parse date
    try:
        dt = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=tz)
    except ValueError:
        raise HTTPException(400, "Invalid date format. Use YYYY-MM-DD")
    
    slots = await availability_service.get_available_slots(dt, serviceId, staffId)
    return {"date": date, "slots": slots}


# ==================== CUSTOMER APPOINTMENT ROUTES ====================

@api_router.post("/appointments")
async def create_appointment(
    appointment_data: AppointmentCreate,
    current_user: dict = Depends(get_current_user)
):
    # Convert datetime to timezone-aware
    start_dt = appointment_data.startDateTime.replace(tzinfo=tz)
    
    result = await booking_service.create_appointment(
        user_id=current_user["sub"],
        service_id=appointment_data.serviceId,
        staff_id=appointment_data.staffId,
        start_datetime=start_dt,
        note_customer=appointment_data.noteCustomer,
        coupon_code=appointment_data.couponCode,
        loyalty_points_used=appointment_data.loyaltyPointsUsed
    )
    
    if not result["success"]:
        raise HTTPException(400, result["message"])
    
    return result


@api_router.get("/appointments/my", response_model=List[AppointmentResponse])
async def get_my_appointments(current_user: dict = Depends(get_current_user)):
    db = get_db()
    appointments = await db.appointments.find(
        {"customerId": current_user["sub"]},
        {"_id": 0}
    ).sort("startDateTime", -1).to_list(1000)
    return appointments


@api_router.patch("/appointments/{appointment_id}/cancel")
async def cancel_appointment(
    appointment_id: str,
    cancel_data: AppointmentCancel,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()
    
    appointment = await db.appointments.find_one({"id": appointment_id}, {"_id": 0})
    if not appointment:
        raise HTTPException(404, "Appointment not found")
    
    if appointment["customerId"] != current_user["sub"]:
        raise HTTPException(403, "Not authorized")
    
    # Check cancel window
    settings = await db.business_settings.find_one({}, {"_id": 0})
    cancel_window = settings.get("cancelWindowHours", 24) if settings else 24
    
    if datetime.now(tz) + timedelta(hours=cancel_window) > appointment["startDateTime"]:
        raise HTTPException(400, f"Cannot cancel within {cancel_window} hours of appointment")
    
    # Cancel
    await db.appointments.update_one(
        {"id": appointment_id},
        {"$set": {
            "status": "cancelled",
            "noteAdmin": cancel_data.reason,
            "updatedAt": datetime.now(tz)
        }}
    )
    
    # Send notification
    await notification_service.send_notification(
        user_id=current_user["sub"],
        channels=["email"],
        template_key="APPT_CANCELLED",
        variables={
            "serviceName": appointment["serviceName"],
            "staffName": appointment["staffName"],
            "reason": cancel_data.reason,
            "manageLink": ""
        },
        appointment_id=appointment_id
    )
    
    return {"success": True, "message": "Appointment cancelled"}


@api_router.get("/appointments/{appointment_id}/ics")
async def get_appointment_ics(
    appointment_id: str,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()
    appointment = await db.appointments.find_one({"id": appointment_id}, {"_id": 0})
    
    if not appointment:
        raise HTTPException(404, "Appointment not found")
    
    if appointment["customerId"] != current_user["sub"]:
        raise HTTPException(403, "Not authorized")
    
    ics_content = await calendar_service.generate_ics_for_appointment(appointment_id)
    
    return Response(
        content=ics_content,
        media_type="text/calendar",
        headers={"Content-Disposition": f"attachment; filename=appointment-{appointment_id}.ics"}
    )


# ==================== CALENDAR ICS FEED ====================

@api_router.get("/calendar/ics/token")
async def get_calendar_token(current_user: dict = Depends(get_current_user)):
    token = await calendar_service.generate_or_get_feed_token(current_user["sub"])
    return {"token": token}


@api_router.get("/calendar/ics/feed")
async def get_calendar_feed(token: str):
    try:
        user_id = await calendar_service.get_user_by_token(token)
        ics_content = await calendar_service.generate_ics_feed(user_id)
        
        return Response(
            content=ics_content,
            media_type="text/calendar",
            headers={"Content-Disposition": "inline; filename=calendar.ics"}
        )
    except ValueError:
        raise HTTPException(404, "Invalid token")


# ==================== COUPON & LOYALTY ====================

@api_router.post("/coupons/validate", response_model=CouponValidateResponse)
async def validate_coupon(
    coupon_data: CouponValidateRequest,
    current_user: dict = Depends(get_current_user)
):
    result = await booking_service.validate_coupon(
        code=coupon_data.code,
        user_id=current_user["sub"],
        service_id=coupon_data.serviceId,
        staff_id=coupon_data.staffId,
        amount=coupon_data.amount
    )
    return result


@api_router.get("/me/loyalty", response_model=LoyaltyBalance)
async def get_loyalty_balance(current_user: dict = Depends(get_current_user)):
    db = get_db()
    
    ledger = await db.loyalty_ledger.aggregate([
        {"$match": {"userId": current_user["sub"]}},
        {"$group": {"_id": None, "balance": {"$sum": "$delta"}}}
    ]).to_list(1)
    
    balance = ledger[0]["balance"] if ledger else 0
    
    # Get recent transactions
    transactions = await db.loyalty_ledger.find(
        {"userId": current_user["sub"]},
        {"_id": 0}
    ).sort("createdAt", -1).limit(20).to_list(20)
    
    return {"balance": balance, "transactions": transactions}


@api_router.patch("/me/notification-preferences")
async def update_notification_preferences(
    prefs: NotificationPreferencesUpdate,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()
    
    await db.notification_preferences.update_one(
        {"userId": current_user["sub"]},
        {"$set": {
            "emailEnabled": prefs.emailEnabled,
            "smsEnabled": prefs.smsEnabled,
            "whatsappEnabled": prefs.whatsappEnabled,
            "updatedAt": datetime.now(tz)
        }},
        upsert=True
    )
    
    return {"success": True}


@api_router.get("/me/notification-preferences", response_model=NotificationPreferencesResponse)
async def get_notification_preferences(current_user: dict = Depends(get_current_user)):
    db = get_db()
    
    prefs = await db.notification_preferences.find_one({"userId": current_user["sub"]}, {"_id": 0})
    if not prefs:
        return {"emailEnabled": True, "smsEnabled": False, "whatsappEnabled": False}
    
    return prefs


# ==================== PAYMENT ROUTES ====================

@api_router.post("/payments/create-intent", response_model=PaymentIntentResponse)
async def create_payment_intent(
    payment_req: PaymentIntentRequest,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()
    
    # Get appointment
    appointment = await db.appointments.find_one({"id": payment_req.appointmentId}, {"_id": 0})
    if not appointment:
        raise HTTPException(404, "Appointment not found")
    
    if appointment["customerId"] != current_user["sub"]:
        raise HTTPException(403, "Not authorized")
    
    # Calculate amount
    amount = (
        appointment["priceSnapshot"] - 
        appointment.get("discountAmount", 0) - 
        appointment.get("loyaltyDiscountAmount", 0)
    )
    
    if amount <= 0:
        raise HTTPException(400, "No payment required")
    
    # Get base URL from request
    base_url = str(request.base_url).rstrip('/')
    
    # Create checkout session
    session = await payment_service.create_checkout_session(
        appointment_id=payment_req.appointmentId,
        amount=float(amount),
        user_id=current_user["sub"],
        base_url=base_url
    )
    
    return session


@api_router.get("/payments/status/{session_id}")
async def get_payment_status(session_id: str):
    status = await payment_service.get_checkout_status(session_id)
    return status


@api_router.post("/payments/webhook/stripe")
async def stripe_webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("stripe-signature", "")
    
    try:
        event = await payment_service.handle_webhook(body, signature)
        return {"received": True}
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        raise HTTPException(400, str(e))


# Import and include admin routes
from admin_routes import router as admin_router
api_router.include_router(admin_router)

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', 'http://localhost:5173,http://localhost:3000').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)
