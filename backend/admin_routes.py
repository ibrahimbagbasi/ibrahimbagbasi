from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import uuid
import os

from database import get_db
from models import *
from auth import get_admin_user
from availability_service import availability_service

TIMEZONE = os.getenv("TIMEZONE", "Europe/Istanbul")
tz = ZoneInfo(TIMEZONE)

router = APIRouter(prefix="/admin", tags=["admin"])


# ==================== APPOINTMENTS ====================

@router.get("/appointments", response_model=List[AppointmentResponse])
async def get_all_appointments(
    status: Optional[str] = None,
    staffId: Optional[str] = None,
    date: Optional[str] = None,
    _: dict = Depends(get_admin_user)
):
    db = get_db()
    
    query = {}
    if status:
        query["status"] = status
    if staffId:
        query["staffId"] = staffId
    if date:
        dt = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=tz)
        next_day = dt + timedelta(days=1)
        query["startDateTime"] = {"$gte": dt, "$lt": next_day}
    
    appointments = await db.appointments.find(query, {"_id": 0}).sort("startDateTime", -1).to_list(1000)
    return appointments


@router.patch("/appointments/{appointment_id}/approve")
async def approve_appointment(
    appointment_id: str,
    approve_data: AppointmentApprove,
    admin_user: dict = Depends(get_admin_user)
):
    db = get_db()
    
    appointment = await db.appointments.find_one({"id": appointment_id}, {"_id": 0})
    if not appointment:
        raise HTTPException(404, "Appointment not found")
    
    await db.appointments.update_one(
        {"id": appointment_id},
        {"$set": {
            "status": "approved",
            "noteAdmin": approve_data.noteAdmin,
            "updatedAt": datetime.now(tz)
        }}
    )
    
    # Log audit
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actorId": admin_user["sub"],
        "action": "APPROVE_APPOINTMENT",
        "entityType": "appointment",
        "entityId": appointment_id,
        "before": {"status": appointment["status"]},
        "after": {"status": "approved"},
        "createdAt": datetime.now(tz)
    })
    
    return {"success": True, "message": "Appointment approved"}


@router.patch("/appointments/{appointment_id}/reject")
async def reject_appointment(
    appointment_id: str,
    reject_data: AppointmentReject,
    admin_user: dict = Depends(get_admin_user)
):
    db = get_db()
    
    appointment = await db.appointments.find_one({"id": appointment_id}, {"_id": 0})
    if not appointment:
        raise HTTPException(404, "Appointment not found")
    
    await db.appointments.update_one(
        {"id": appointment_id},
        {"$set": {
            "status": "rejected",
            "noteAdmin": reject_data.reason,
            "updatedAt": datetime.now(tz)
        }}
    )
    
    # Log audit
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actorId": admin_user["sub"],
        "action": "REJECT_APPOINTMENT",
        "entityType": "appointment",
        "entityId": appointment_id,
        "before": {"status": appointment["status"]},
        "after": {"status": "rejected"},
        "createdAt": datetime.now(tz)
    })
    
    return {"success": True, "message": "Appointment rejected"}


@router.patch("/appointments/{appointment_id}/complete")
async def complete_appointment(
    appointment_id: str,
    admin_user: dict = Depends(get_admin_user)
):
    db = get_db()
    
    appointment = await db.appointments.find_one({"id": appointment_id}, {"_id": 0})
    if not appointment:
        raise HTTPException(404, "Appointment not found")
    
    await db.appointments.update_one(
        {"id": appointment_id},
        {"$set": {
            "status": "completed",
            "updatedAt": datetime.now(tz)
        }}
    )
    
    # Award loyalty points
    settings = await db.business_settings.find_one({}, {"_id": 0})
    if settings:
        earn_rate = settings.get("loyaltyEarnRate", 0.05)
        points = int(appointment["priceSnapshot"] * earn_rate * 100)
        
        if points > 0:
            await db.loyalty_ledger.insert_one({
                "id": str(uuid.uuid4()),
                "userId": appointment["customerId"],
                "delta": points,
                "reason": "earned",
                "appointmentId": appointment_id,
                "createdAt": datetime.now(tz)
            })
    
    # Log audit
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actorId": admin_user["sub"],
        "action": "COMPLETE_APPOINTMENT",
        "entityType": "appointment",
        "entityId": appointment_id,
        "createdAt": datetime.now(tz)
    })
    
    return {"success": True, "message": "Appointment completed"}


@router.patch("/appointments/{appointment_id}/no-show")
async def mark_no_show(
    appointment_id: str,
    admin_user: dict = Depends(get_admin_user)
):
    db = get_db()
    
    appointment = await db.appointments.find_one({"id": appointment_id}, {"_id": 0})
    if not appointment:
        raise HTTPException(404, "Appointment not found")
    
    await db.appointments.update_one(
        {"id": appointment_id},
        {"$set": {
            "status": "no_show",
            "updatedAt": datetime.now(tz)
        }}
    )
    
    # Log audit
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actorId": admin_user["sub"],
        "action": "MARK_NO_SHOW",
        "entityType": "appointment",
        "entityId": appointment_id,
        "createdAt": datetime.now(tz)
    })
    
    return {"success": True, "message": "Marked as no-show"}


@router.patch("/appointments/{appointment_id}/reschedule")
async def reschedule_appointment(
    appointment_id: str,
    reschedule_data: AppointmentReschedule,
    admin_user: dict = Depends(get_admin_user)
):
    db = get_db()
    
    appointment = await db.appointments.find_one({"id": appointment_id}, {"_id": 0})
    if not appointment:
        raise HTTPException(404, "Appointment not found")
    
    # New start time with timezone
    new_start = reschedule_data.newStartDateTime.replace(tzinfo=tz)
    new_staff_id = reschedule_data.newStaffId or appointment["staffId"]
    
    # Calculate end time
    settings = await db.business_settings.find_one({}, {"_id": 0})
    buffer_min = settings.get("bufferMin", 10) if settings else 10
    new_end = new_start + timedelta(minutes=appointment["durationSnapshot"] + buffer_min)
    
    # Validate new slot
    # Check working hours
    day_of_week = new_start.weekday()
    working_hours = await db.working_hours.find_one({"dayOfWeek": day_of_week}, {"_id": 0})
    
    if not working_hours or working_hours.get("isClosed"):
        raise HTTPException(400, "Outside working hours")
    
    # Parse working hours
    work_start_str = working_hours.get("startTime", "09:00")
    work_end_str = working_hours.get("endTime", "18:00")
    work_start_hour, work_start_min = map(int, work_start_str.split(":"))
    work_end_hour, work_end_min = map(int, work_end_str.split(":"))
    
    work_start = new_start.replace(hour=work_start_hour, minute=work_start_min, second=0)
    work_end = new_start.replace(hour=work_end_hour, minute=work_end_min, second=0)
    
    if new_start < work_start or new_end > work_end:
        raise HTTPException(400, "Appointment time outside working hours")
    
    # Check for conflicts (excluding current appointment)
    conflict = await db.appointments.find_one({
        "staffId": new_staff_id,
        "id": {"$ne": appointment_id},
        "startDateTime": {"$lt": new_end},
        "endDateTime": {"$gt": new_start},
        "status": {"$in": ["pending", "approved"]}
    })
    
    if conflict:
        raise HTTPException(400, "Conflicts with another appointment")
    
    # Get new staff name
    if reschedule_data.newStaffId:
        staff = await db.staff.find_one({"id": new_staff_id}, {"_id": 0})
        staff_name = staff["displayName"] if staff else appointment["staffName"]
    else:
        staff_name = appointment["staffName"]
    
    # Update appointment
    await db.appointments.update_one(
        {"id": appointment_id},
        {"$set": {
            "startDateTime": new_start,
            "endDateTime": new_end,
            "staffId": new_staff_id,
            "staffName": staff_name,
            "noteAdmin": reschedule_data.adminNote,
            "updatedAt": datetime.now(tz)
        }}
    )
    
    # Log audit
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actorId": admin_user["sub"],
        "action": "RESCHEDULE_APPOINTMENT",
        "entityType": "appointment",
        "entityId": appointment_id,
        "before": {
            "startDateTime": appointment["startDateTime"].isoformat(),
            "staffId": appointment["staffId"]
        },
        "after": {
            "startDateTime": new_start.isoformat(),
            "staffId": new_staff_id
        },
        "createdAt": datetime.now(tz)
    })
    
    return {"success": True, "message": "Appointment rescheduled"}


# ==================== SERVICES ====================

@router.post("/services", response_model=ServiceResponse)
async def create_service(service_data: ServiceCreate, _: dict = Depends(get_admin_user)):
    db = get_db()
    
    service_id = str(uuid.uuid4())
    service = {
        "id": service_id,
        **service_data.dict(),
        "createdAt": datetime.now(tz),
        "updatedAt": datetime.now(tz)
    }
    
    await db.services.insert_one(service)
    return service


@router.get("/services", response_model=List[ServiceResponse])
async def get_all_services(_: dict = Depends(get_admin_user)):
    db = get_db()
    services = await db.services.find({}, {"_id": 0}).to_list(1000)
    return services


@router.put("/services/{service_id}", response_model=ServiceResponse)
async def update_service(
    service_id: str,
    service_data: ServiceCreate,
    _: dict = Depends(get_admin_user)
):
    db = get_db()
    
    await db.services.update_one(
        {"id": service_id},
        {"$set": {
            **service_data.dict(),
            "updatedAt": datetime.now(tz)
        }}
    )
    
    updated = await db.services.find_one({"id": service_id}, {"_id": 0})
    return updated


@router.delete("/services/{service_id}")
async def delete_service(service_id: str, _: dict = Depends(get_admin_user)):
    db = get_db()
    await db.services.update_one({"id": service_id}, {"$set": {"isActive": False}})
    return {"success": True}


# ==================== STAFF ====================

@router.post("/staff", response_model=StaffResponse)
async def create_staff(staff_data: StaffCreate, _: dict = Depends(get_admin_user)):
    db = get_db()
    
    staff_id = str(uuid.uuid4())
    staff = {
        "id": staff_id,
        **staff_data.dict(),
        "createdAt": datetime.now(tz),
        "updatedAt": datetime.now(tz)
    }
    
    await db.staff.insert_one(staff)
    return staff


@router.get("/staff", response_model=List[StaffResponse])
async def get_all_staff(_: dict = Depends(get_admin_user)):
    db = get_db()
    staff = await db.staff.find({}, {"_id": 0}).to_list(1000)
    return staff


@router.put("/staff/{staff_id}", response_model=StaffResponse)
async def update_staff(
    staff_id: str,
    staff_data: StaffCreate,
    _: dict = Depends(get_admin_user)
):
    db = get_db()
    
    await db.staff.update_one(
        {"id": staff_id},
        {"$set": {
            **staff_data.dict(),
            "updatedAt": datetime.now(tz)
        }}
    )
    
    updated = await db.staff.find_one({"id": staff_id}, {"_id": 0})
    return updated


@router.delete("/staff/{staff_id}")
async def delete_staff(staff_id: str, _: dict = Depends(get_admin_user)):
    db = get_db()
    await db.staff.update_one({"id": staff_id}, {"$set": {"isActive": False}})
    return {"success": True}


# ==================== WORKING HOURS ====================

@router.get("/working-hours", response_model=List[WorkingHoursResponse])
async def get_working_hours(_: dict = Depends(get_admin_user)):
    db = get_db()
    hours = await db.working_hours.find({}, {"_id": 0}).sort("dayOfWeek", 1).to_list(7)
    return hours


@router.put("/working-hours/{day_of_week}")
async def update_working_hours(
    day_of_week: int,
    hours_data: WorkingHoursCreate,
    _: dict = Depends(get_admin_user)
):
    db = get_db()
    
    existing = await db.working_hours.find_one({"dayOfWeek": day_of_week})
    if existing:
        await db.working_hours.update_one(
            {"dayOfWeek": day_of_week},
            {"$set": hours_data.dict()}
        )
    else:
        await db.working_hours.insert_one({
            "id": str(uuid.uuid4()),
            **hours_data.dict()
        })
    
    return {"success": True}


# ==================== SPECIAL CLOSURES ====================

@router.post("/special-closures", response_model=SpecialClosureResponse)
async def create_closure(closure_data: SpecialClosureCreate, _: dict = Depends(get_admin_user)):
    db = get_db()
    
    closure_id = str(uuid.uuid4())
    closure = {
        "id": closure_id,
        **closure_data.dict()
    }
    
    await db.special_closures.insert_one(closure)
    return closure


@router.get("/special-closures", response_model=List[SpecialClosureResponse])
async def get_closures(_: dict = Depends(get_admin_user)):
    db = get_db()
    closures = await db.special_closures.find({}, {"_id": 0}).to_list(1000)
    return closures


@router.delete("/special-closures/{closure_id}")
async def delete_closure(closure_id: str, _: dict = Depends(get_admin_user)):
    db = get_db()
    await db.special_closures.delete_one({"id": closure_id})
    return {"success": True}


# ==================== COUPONS ====================

@router.post("/coupons", response_model=CouponResponse)
async def create_coupon(coupon_data: CouponCreate, _: dict = Depends(get_admin_user)):
    db = get_db()
    
    # Check if code exists
    existing = await db.coupons.find_one({"code": coupon_data.code})
    if existing:
        raise HTTPException(400, "Coupon code already exists")
    
    coupon_id = str(uuid.uuid4())
    coupon = {
        "id": coupon_id,
        **coupon_data.dict(),
        "currentUsage": 0
    }
    
    await db.coupons.insert_one(coupon)
    return coupon


@router.get("/coupons", response_model=List[CouponResponse])
async def get_coupons(_: dict = Depends(get_admin_user)):
    db = get_db()
    coupons = await db.coupons.find({}, {"_id": 0}).to_list(1000)
    
    # Get usage counts
    for coupon in coupons:
        count = await db.coupon_redemptions.count_documents({"couponId": coupon["id"]})
        coupon["currentUsage"] = count
    
    return coupons


@router.put("/coupons/{coupon_id}")
async def update_coupon(
    coupon_id: str,
    coupon_data: CouponCreate,
    _: dict = Depends(get_admin_user)
):
    db = get_db()
    
    await db.coupons.update_one(
        {"id": coupon_id},
        {"$set": coupon_data.dict()}
    )
    
    return {"success": True}


@router.delete("/coupons/{coupon_id}")
async def delete_coupon(coupon_id: str, _: dict = Depends(get_admin_user)):
    db = get_db()
    await db.coupons.update_one({"id": coupon_id}, {"$set": {"isActive": False}})
    return {"success": True}


# ==================== SETTINGS ====================

@router.get("/settings", response_model=BusinessSettingsResponse)
async def get_settings(_: dict = Depends(get_admin_user)):
    db = get_db()
    settings = await db.business_settings.find_one({}, {"_id": 0})
    return settings


@router.patch("/settings")
async def update_settings(
    settings_data: BusinessSettingsUpdate,
    _: dict = Depends(get_admin_user)
):
    db = get_db()
    
    update_data = {k: v for k, v in settings_data.dict().items() if v is not None}
    
    await db.business_settings.update_one(
        {},
        {"$set": update_data},
        upsert=True
    )
    
    return {"success": True}


# ==================== LOGS ====================

@router.get("/notification-logs")
async def get_notification_logs(limit: int = 100, _: dict = Depends(get_admin_user)):
    db = get_db()
    logs = await db.notification_logs.find({}, {"_id": 0}).sort("createdAt", -1).limit(limit).to_list(limit)
    return logs


@router.get("/audit-logs")
async def get_audit_logs(limit: int = 100, _: dict = Depends(get_admin_user)):
    db = get_db()
    logs = await db.audit_logs.find({}, {"_id": 0}).sort("createdAt", -1).limit(limit).to_list(limit)
    return logs
