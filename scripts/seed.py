#!/usr/bin/env python3
"""
Seed script for Salon Booking Platform
Creates sample services, staff, and coupons
"""
import asyncio
import sys
import os
from pathlib import Path
from datetime import datetime, timezone
import uuid

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'backend'))

from database import connect_db, get_db

async def seed_database():
    print("🌱 Seeding database...")
    
    await connect_db()
    db = get_db()
    
    # Clear existing data (optional)
    print("Clearing existing data...")
    await db.services.delete_many({})
    await db.staff.delete_many({})
    await db.coupons.delete_many({})
    
    # Create Services
    print("Creating services...")
    services = [
        {
            "id": str(uuid.uuid4()),
            "name": "Classic Haircut",
            "description": "Professional haircut with styling",
            "category": "Haircut",
            "durationMin": 30,
            "price": 50.0,
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Premium Haircut & Beard Trim",
            "description": "Complete grooming experience with haircut and beard styling",
            "category": "Haircut",
            "durationMin": 45,
            "price": 75.0,
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Beard Trim & Shape",
            "description": "Professional beard trimming and shaping",
            "category": "Beard",
            "durationMin": 20,
            "price": 30.0,
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Hot Towel Shave",
            "description": "Traditional hot towel shave with premium products",
            "category": "Shave",
            "durationMin": 30,
            "price": 45.0,
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Hair Coloring",
            "description": "Professional hair coloring service",
            "category": "Color",
            "durationMin": 60,
            "price": 100.0,
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Scalp Treatment",
            "description": "Relaxing scalp massage and treatment",
            "category": "Treatment",
            "durationMin": 40,
            "price": 60.0,
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        }
    ]
    
    result = await db.services.insert_many(services)
    print(f"✅ Created {len(result.inserted_ids)} services")
    
    # Get service IDs for staff specialties
    service_ids = [s["id"] for s in services]
    
    # Create Staff
    print("Creating staff members...")
    staff_members = [
        {
            "id": str(uuid.uuid4()),
            "displayName": "Marco Silva",
            "specialties": service_ids[:4],  # Haircut, Beard, Shave services
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "displayName": "Elena Rodriguez",
            "specialties": [service_ids[0], service_ids[1], service_ids[4], service_ids[5]],  # Haircut and Color
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "displayName": "Ahmed Hassan",
            "specialties": service_ids[:3],  # Haircut and Beard services
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "displayName": "Sophie Laurent",
            "specialties": [service_ids[0], service_ids[4], service_ids[5]],  # Haircut, Color, Treatment
            "isActive": True,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        }
    ]
    
    result = await db.staff.insert_many(staff_members)
    print(f"✅ Created {len(result.inserted_ids)} staff members")
    
    # Create Sample Coupons
    print("Creating coupons...")
    coupons = [
        {
            "id": str(uuid.uuid4()),
            "code": "WELCOME10",
            "type": "percent",
            "value": 10.0,
            "minAmount": 0,
            "startAt": None,
            "endAt": None,
            "usageLimitTotal": 100,
            "usageLimitPerUser": 1,
            "allowedServiceIds": [],
            "allowedCategoryIds": [],
            "allowedStaffIds": [],
            "firstBookingOnly": True,
            "isActive": True,
            "currentUsage": 0
        },
        {
            "id": str(uuid.uuid4()),
            "code": "SUMMER20",
            "type": "percent",
            "value": 20.0,
            "minAmount": 50.0,
            "startAt": None,
            "endAt": None,
            "usageLimitTotal": 50,
            "usageLimitPerUser": 1,
            "allowedServiceIds": [],
            "allowedCategoryIds": [],
            "allowedStaffIds": [],
            "firstBookingOnly": False,
            "isActive": True,
            "currentUsage": 0
        },
        {
            "id": str(uuid.uuid4()),
            "code": "VIP50",
            "type": "fixed",
            "value": 50.0,
            "minAmount": 100.0,
            "startAt": None,
            "endAt": None,
            "usageLimitTotal": 20,
            "usageLimitPerUser": 1,
            "allowedServiceIds": [],
            "allowedCategoryIds": [],
            "allowedStaffIds": [],
            "firstBookingOnly": False,
            "isActive": True,
            "currentUsage": 0
        }
    ]
    
    result = await db.coupons.insert_many(coupons)
    print(f"✅ Created {len(result.inserted_ids)} coupons")
    
    print("\n🎉 Database seeded successfully!")
    print("\n📝 Summary:")
    print(f"  - Services: {len(services)}")
    print(f"  - Staff: {len(staff_members)}")
    print(f"  - Coupons: {len(coupons)}")
    print(f"\n🔑 Admin Login: admin@salon.com / admin123")
    print(f"💰 Test Coupons: WELCOME10, SUMMER20, VIP50")

if __name__ == "__main__":
    asyncio.run(seed_database())
