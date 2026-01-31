from ics import Calendar, Event as ICSEvent
from datetime import datetime, timezone
from typing import List
import uuid
from database import get_db


class CalendarService:
    async def generate_ics_for_appointment(self, appointment_id: str) -> str:
        db = get_db()
        appointment = await db.appointments.find_one({"id": appointment_id}, {"_id": 0})
        
        if not appointment:
            raise ValueError("Appointment not found")
        
        calendar = Calendar()
        event = ICSEvent()
        
        event.name = f"{appointment['serviceName']} with {appointment['staffName']}"
        event.begin = appointment['startDateTime']
        event.end = appointment['endDateTime']
        event.description = f"Service: {appointment['serviceName']}\nStaff: {appointment['staffName']}\nNote: {appointment.get('noteCustomer', '')}\nPrice: ${appointment['priceSnapshot']}"
        event.uid = appointment_id
        
        calendar.events.add(event)
        
        return str(calendar)
    
    async def generate_ics_feed(self, user_id: str) -> str:
        db = get_db()
        
        # Get future appointments
        appointments = await db.appointments.find({
            "customerId": user_id,
            "startDateTime": {"$gte": datetime.now(timezone.utc)},
            "status": {"$in": ["approved", "pending"]}
        }, {"_id": 0}).to_list(1000)
        
        calendar = Calendar()
        calendar.creator = "Salon Booking Platform"
        
        for appointment in appointments:
            event = ICSEvent()
            event.name = f"{appointment['serviceName']} with {appointment['staffName']}"
            event.begin = appointment['startDateTime']
            event.end = appointment['endDateTime']
            event.description = f"Service: {appointment['serviceName']}\nStaff: {appointment['staffName']}\nStatus: {appointment['status']}\nPrice: ${appointment['priceSnapshot']}"
            event.uid = appointment['id']
            calendar.events.add(event)
        
        return str(calendar)
    
    async def generate_or_get_feed_token(self, user_id: str) -> str:
        db = get_db()
        
        # Check if token exists
        existing = await db.calendar_tokens.find_one({"userId": user_id}, {"_id": 0})
        if existing:
            return existing["token"]
        
        # Generate new token
        token = str(uuid.uuid4())
        await db.calendar_tokens.insert_one({
            "userId": user_id,
            "token": token,
            "createdAt": datetime.now(timezone.utc)
        })
        
        return token
    
    async def get_user_by_token(self, token: str) -> str:
        db = get_db()
        record = await db.calendar_tokens.find_one({"token": token}, {"_id": 0})
        if not record:
            raise ValueError("Invalid token")
        return record["userId"]


calendar_service = CalendarService()
