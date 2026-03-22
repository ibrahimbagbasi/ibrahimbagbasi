"""System settings routes for self-hosted deployment configuration"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
from database import get_db
from models import SystemSettings, SystemSettingsUpdate
from auth import get_current_active_user

router = APIRouter(prefix="/api/admin/system", tags=["System Settings"])

@router.get("/settings")
async def get_system_settings(current_user: dict = Depends(get_current_active_user)):
    """Get current system settings"""
    db = get_db()
    settings = await db.system_settings.find_one({}, {"_id": 0})
    
    if not settings:
        # Create default settings if not exists
        default_settings = SystemSettings().dict()
        await db.system_settings.insert_one(default_settings)
        return default_settings
    
    return settings

@router.put("/settings")
async def update_system_settings(
    updates: SystemSettingsUpdate,
    current_user = Depends(get_current_active_user)
):
    """Update system settings (admin only)"""
    db = get_db()
    
    # Check if user is admin
    if not current_user.is_superadmin:
        raise HTTPException(status_code=403, detail="Sadece admin kullanıcılar sistem ayarlarını değiştirebilir")
    
    # Get existing settings
    existing = await db.system_settings.find_one({})
    
    if not existing:
        # Create new if doesn't exist
        new_settings = SystemSettings(**updates.dict(exclude_none=True))
        await db.system_settings.insert_one(new_settings.dict())
        return new_settings
    
    # Update existing
    update_data = updates.dict(exclude_none=True)
    if update_data:
        from datetime import datetime, timezone
        update_data["updated_at"] = datetime.now(timezone.utc)
        
        await db.system_settings.update_one(
            {"id": existing["id"]},
            {"$set": update_data}
        )
    
    # Return updated settings
    updated = await db.system_settings.find_one({"id": existing["id"]}, {"_id": 0})
    return updated

@router.get("/info")
async def get_installation_info():
    """Get public installation info (no auth required)"""
    db = get_db()
    settings = await db.system_settings.find_one({}, {"_id": 0})
    
    if not settings:
        return {
            "app_name": "SignalForge AI News Engine",
            "deployment_type": "self_hosted",
            "configured": False
        }
    
    return {
        "app_name": settings.get("app_name", "SignalForge AI News Engine"),
        "deployment_type": settings.get("deployment_type", "self_hosted"),
        "configured": True,
        "default_language": settings.get("default_language", "tr")
    }
