from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import os
from typing import Optional

client: Optional[AsyncIOMotorClient] = None
db: Optional[AsyncIOMotorDatabase] = None


async def connect_db():
    global client, db
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    db_name = os.environ.get('DB_NAME', 'salon_booking')
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Create indexes
    await db.appointments.create_index([("staffId", 1), ("startDateTime", 1)])
    await db.appointments.create_index([("customerId", 1), ("startDateTime", -1)])
    await db.appointments.create_index([("status", 1)])
    await db.slot_holds.create_index("expiresAt", expireAfterSeconds=0)
    await db.users.create_index("email", unique=True, sparse=True)
    await db.users.create_index("phone", unique=True, sparse=True)
    await db.coupons.create_index("code", unique=True)
    await db.notification_jobs.create_index([("runAt", 1), ("status", 1)])
    
    print("Database connected and indexes created")


async def close_db():
    global client
    if client:
        client.close()


def get_db() -> AsyncIOMotorDatabase:
    return db
