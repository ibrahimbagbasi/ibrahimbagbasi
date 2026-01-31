from datetime import datetime, timedelta
from typing import List, Dict, Optional
from zoneinfo import ZoneInfo
from database import get_db
import os

TIMEZONE = os.getenv("TIMEZONE", "Europe/Istanbul")


class AvailabilityService:
    def __init__(self):
        self.tz = ZoneInfo(TIMEZONE)
    
    async def get_working_hours(self, day_of_week: int) -> Optional[dict]:
        db = get_db()
        hours = await db.working_hours.find_one({"dayOfWeek": day_of_week}, {"_id": 0})
        return hours
    
    async def get_special_closures(self, date_str: str) -> Optional[dict]:
        db = get_db()
        closure = await db.special_closures.find_one({"date": date_str}, {"_id": 0})
        return closure
    
    async def get_staff_appointments(self, staff_id: str, date: datetime) -> List[dict]:
        db = get_db()
        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)
        
        appointments = await db.appointments.find({
            "staffId": staff_id,
            "startDateTime": {"$gte": start_of_day, "$lt": end_of_day},
            "status": {"$in": ["pending", "approved"]}
        }, {"_id": 0}).to_list(1000)
        
        return appointments
    
    async def get_slot_holds(self, staff_id: str, date: datetime) -> List[dict]:
        db = get_db()
        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)
        
        holds = await db.slot_holds.find({
            "staffId": staff_id,
            "startDateTime": {"$gte": start_of_day, "$lt": end_of_day},
            "expiresAt": {"$gt": datetime.now(self.tz)}
        }, {"_id": 0}).to_list(1000)
        
        return holds
    
    def is_slot_available(
        self,
        start_time: datetime,
        duration_min: int,
        buffer_min: int,
        appointments: List[dict],
        holds: List[dict],
        working_hours: dict,
        closure: Optional[dict]
    ) -> bool:
        end_time = start_time + timedelta(minutes=duration_min + buffer_min)
        
        # Check closure
        if closure:
            if closure.get("isFullDay"):
                return False
            # Check time ranges
            for range_item in closure.get("ranges", []):
                # Parse closure times
                pass  # Simplified for MVP
        
        # Check working hours
        if working_hours.get("isClosed"):
            return False
        
        # Parse working hours
        work_start_str = working_hours.get("startTime", "09:00")
        work_end_str = working_hours.get("endTime", "18:00")
        work_start_hour, work_start_min = map(int, work_start_str.split(":"))
        work_end_hour, work_end_min = map(int, work_end_str.split(":"))
        
        work_start = start_time.replace(hour=work_start_hour, minute=work_start_min, second=0, microsecond=0)
        work_end = start_time.replace(hour=work_end_hour, minute=work_end_min, second=0, microsecond=0)
        
        if start_time < work_start or end_time > work_end:
            return False
        
        # Check breaks
        for break_item in working_hours.get("breaks", []):
            break_start_str = break_item.get("startTime")
            break_end_str = break_item.get("endTime")
            if break_start_str and break_end_str:
                break_start_hour, break_start_min = map(int, break_start_str.split(":"))
                break_end_hour, break_end_min = map(int, break_end_str.split(":"))
                break_start = start_time.replace(hour=break_start_hour, minute=break_start_min)
                break_end = start_time.replace(hour=break_end_hour, minute=break_end_min)
                
                # Check overlap
                if not (end_time <= break_start or start_time >= break_end):
                    return False
        
        # Check appointments
        for appt in appointments:
            appt_start = appt["startDateTime"]
            appt_end = appt["endDateTime"]
            # Check overlap
            if not (end_time <= appt_start or start_time >= appt_end):
                return False
        
        # Check holds
        for hold in holds:
            hold_start = hold["startDateTime"]
            hold_end = hold["endDateTime"]
            if not (end_time <= hold_start or start_time >= hold_end):
                return False
        
        return True
    
    async def get_available_slots(
        self,
        date: datetime,
        service_id: str,
        staff_id: Optional[str] = None
    ) -> List[str]:
        db = get_db()
        
        # Get service
        service = await db.services.find_one({"id": service_id}, {"_id": 0})
        if not service:
            return []
        
        duration_min = service["durationMin"]
        
        # Get settings
        settings = await db.business_settings.find_one({}, {"_id": 0})
        if not settings:
            settings = {"slotStepMin": 15, "bufferMin": 10}
        
        slot_step = settings.get("slotStepMin", 15)
        buffer_min = settings.get("bufferMin", 10)
        
        # Get staff list
        staff_list = []
        if staff_id:
            staff = await db.staff.find_one({"id": staff_id, "isActive": True}, {"_id": 0})
            if staff and service_id in staff.get("specialties", []):
                staff_list = [staff]
        else:
            staff_list = await db.staff.find({
                "isActive": True,
                "specialties": service_id
            }, {"_id": 0}).to_list(1000)
        
        if not staff_list:
            return []
        
        # Get working hours and closures
        day_of_week = date.weekday()
        working_hours = await self.get_working_hours(day_of_week)
        if not working_hours or working_hours.get("isClosed"):
            return []
        
        date_str = date.strftime("%Y-%m-%d")
        closure = await self.get_special_closures(date_str)
        
        # Generate slots
        work_start_str = working_hours.get("startTime", "09:00")
        work_end_str = working_hours.get("endTime", "18:00")
        work_start_hour, work_start_min = map(int, work_start_str.split(":"))
        work_end_hour, work_end_min = map(int, work_end_str.split(":"))
        
        current = date.replace(hour=work_start_hour, minute=work_start_min, second=0, microsecond=0)
        end = date.replace(hour=work_end_hour, minute=work_end_min, second=0, microsecond=0)
        
        available_slots = set()
        
        while current + timedelta(minutes=duration_min + buffer_min) <= end:
            # Check if any staff has this slot available
            for staff in staff_list:
                appointments = await self.get_staff_appointments(staff["id"], date)
                holds = await self.get_slot_holds(staff["id"], date)
                
                if self.is_slot_available(
                    current,
                    duration_min,
                    buffer_min,
                    appointments,
                    holds,
                    working_hours,
                    closure
                ):
                    available_slots.add(current.strftime("%H:%M"))
                    break
            
            current += timedelta(minutes=slot_step)
        
        return sorted(list(available_slots))


availability_service = AvailabilityService()
