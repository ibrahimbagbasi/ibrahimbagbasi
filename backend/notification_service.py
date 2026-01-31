from abc import ABC, abstractmethod
from typing import Dict, Optional, List
from datetime import datetime, timezone
import os
from database import get_db


class NotificationProvider(ABC):
    @abstractmethod
    async def send(self, to: str, message: str, template_vars: Dict = None) -> dict:
        pass


class EmailProvider(NotificationProvider):
    async def send(self, to: str, message: str, template_vars: Dict = None) -> dict:
        # Mock email sending for MVP
        print(f"[EMAIL] To: {to}")
        print(f"[EMAIL] Message: {message}")
        return {"success": True, "provider": "email", "messageId": f"email_{datetime.now().timestamp()}"}


class SMSProvider(NotificationProvider):
    def __init__(self):
        self.available = bool(
            os.getenv("TWILIO_ACCOUNT_SID") and 
            os.getenv("TWILIO_AUTH_TOKEN") and 
            os.getenv("TWILIO_PHONE_NUMBER")
        )
        if self.available:
            try:
                from twilio.rest import Client
                self.client = Client(
                    os.getenv("TWILIO_ACCOUNT_SID"),
                    os.getenv("TWILIO_AUTH_TOKEN")
                )
                self.from_number = os.getenv("TWILIO_PHONE_NUMBER")
            except Exception as e:
                print(f"Twilio SMS initialization failed: {e}")
                self.available = False
    
    async def send(self, to: str, message: str, template_vars: Dict = None) -> dict:
        if not self.available:
            print(f"[SMS MOCK] To: {to}")
            print(f"[SMS MOCK] Message: {message}")
            return {"success": True, "provider": "sms", "messageId": "mock", "note": "Twilio not configured"}
        
        try:
            msg = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to
            )
            return {"success": True, "provider": "sms", "messageId": msg.sid}
        except Exception as e:
            print(f"SMS send failed: {e}")
            return {"success": False, "provider": "sms", "error": str(e)}


class WhatsAppProvider(NotificationProvider):
    def __init__(self):
        self.available = bool(
            os.getenv("TWILIO_ACCOUNT_SID") and 
            os.getenv("TWILIO_AUTH_TOKEN") and 
            os.getenv("TWILIO_WHATSAPP_NUMBER")
        )
        if self.available:
            try:
                from twilio.rest import Client
                self.client = Client(
                    os.getenv("TWILIO_ACCOUNT_SID"),
                    os.getenv("TWILIO_AUTH_TOKEN")
                )
                self.from_number = os.getenv("TWILIO_WHATSAPP_NUMBER")
            except Exception as e:
                print(f"Twilio WhatsApp initialization failed: {e}")
                self.available = False
    
    async def send(self, to: str, message: str, template_vars: Dict = None) -> dict:
        if not self.available:
            print(f"[WHATSAPP MOCK] To: {to}")
            print(f"[WHATSAPP MOCK] Message: {message}")
            return {"success": True, "provider": "whatsapp", "messageId": "mock", "note": "Twilio WhatsApp not configured"}
        
        try:
            # Format WhatsApp number
            if not to.startswith("whatsapp:"):
                to = f"whatsapp:{to}"
            
            msg = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to
            )
            return {"success": True, "provider": "whatsapp", "messageId": msg.sid}
        except Exception as e:
            print(f"WhatsApp send failed: {e}")
            return {"success": False, "provider": "whatsapp", "error": str(e)}


class NotificationService:
    def __init__(self):
        self.providers = {
            "email": EmailProvider(),
            "sms": SMSProvider(),
            "whatsapp": WhatsAppProvider()
        }
        self.templates = {
            "APPT_CREATED": "Your appointment has been created for {serviceName} with {staffName} on {date} at {time}. {manageLink}",
            "APPT_APPROVED": "Your appointment has been approved! {serviceName} with {staffName} on {date} at {time}. {manageLink}",
            "APPT_REJECTED": "Your appointment request has been rejected. Reason: {reason}. {manageLink}",
            "APPT_CANCELLED": "Your appointment has been cancelled. {reason} {manageLink}",
            "APPT_RESCHEDULED": "Your appointment has been rescheduled to {date} at {time}. {serviceName} with {staffName}. {manageLink}",
            "REMINDER_24H": "Reminder: You have an appointment tomorrow at {time} for {serviceName} with {staffName}. {manageLink}",
            "REMINDER_2H": "Reminder: Your appointment is in 2 hours at {time} for {serviceName} with {staffName}. {manageLink}",
        }
    
    def format_template(self, template_key: str, variables: Dict) -> str:
        template = self.templates.get(template_key, "")
        for key, value in variables.items():
            template = template.replace(f"{{{key}}}", str(value))
        return template
    
    async def send_notification(
        self,
        user_id: str,
        channels: List[str],
        template_key: str,
        variables: Dict,
        appointment_id: Optional[str] = None
    ):
        db = get_db()
        
        # Get user contact info and preferences
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            return
        
        prefs = await db.notification_preferences.find_one({"userId": user_id}, {"_id": 0})
        if not prefs:
            prefs = {"emailEnabled": True, "smsEnabled": False, "whatsappEnabled": False}
        
        message = self.format_template(template_key, variables)
        
        for channel in channels:
            # Check if channel enabled
            if channel == "email" and not prefs.get("emailEnabled", True):
                continue
            if channel == "sms" and not prefs.get("smsEnabled", False):
                continue
            if channel == "whatsapp" and not prefs.get("whatsappEnabled", False):
                continue
            
            # Get contact
            contact = None
            if channel == "email":
                contact = user.get("email")
            elif channel in ["sms", "whatsapp"]:
                contact = user.get("phone")
            
            if not contact:
                continue
            
            # Send
            provider = self.providers.get(channel)
            if provider:
                result = await provider.send(contact, message, variables)
                
                # Log
                await db.notification_logs.insert_one({
                    "userId": user_id,
                    "appointmentId": appointment_id,
                    "channel": channel,
                    "to": contact,
                    "templateKey": template_key,
                    "message": message,
                    "result": result,
                    "createdAt": datetime.now(timezone.utc)
                })


notification_service = NotificationService()
