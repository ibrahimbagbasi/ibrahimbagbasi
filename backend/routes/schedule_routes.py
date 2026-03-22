"""SignalForge - Scheduling & Publishing Routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Optional
from datetime import datetime
from pydantic import BaseModel

from models import User
from auth import get_current_active_user
from services import (
    SchedulingService, PublishingService, ContentGenerationService,
    WorkspaceService, AccountService
)

router = APIRouter(prefix="/api/schedule", tags=["Scheduling & Publishing"])

class CreateScheduleRequest(BaseModel):
    post_id: str
    account_id: str
    scheduled_at: datetime
    priority: int = 5

class RescheduleRequest(BaseModel):
    new_time: datetime

@router.post("")
async def create_schedule(
    request: CreateScheduleRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Zamanlama oluştur"""
    # Verify post exists and get workspace
    post = await ContentGenerationService.get_post(request.post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        post.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    schedule = await SchedulingService.create_schedule(
        request.post_id,
        request.account_id,
        post.workspace_id,
        request.scheduled_at,
        request.priority
    )
    
    return {
        "id": schedule.id,
        "post_id": schedule.post_id,
        "account_id": schedule.account_id,
        "scheduled_at": schedule.scheduled_at,
        "status": schedule.status
    }

@router.post("/auto-schedule")
async def auto_schedule(
    post_id: str,
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Otomatik en uygun zamana zamanla"""
    post = await ContentGenerationService.get_post(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        post.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    schedule = await SchedulingService.auto_schedule_post(
        post_id, account_id, post.workspace_id
    )
    
    return {
        "id": schedule.id,
        "scheduled_at": schedule.scheduled_at,
        "status": schedule.status
    }

@router.get("/queue")
async def get_schedule_queue(
    workspace_id: str,
    account_id: Optional[str] = None,
    days_ahead: int = 7,
    current_user: User = Depends(get_current_active_user)
):
    """Zamanlama kuyruğunu getir"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    schedules = await SchedulingService.get_schedule_queue(
        workspace_id, account_id, days_ahead
    )
    
    return [
        {
            "id": s.id,
            "post_id": s.post_id,
            "account_id": s.account_id,
            "scheduled_at": s.scheduled_at,
            "priority": s.priority,
            "status": s.status,
            "retry_count": s.retry_count
        }
        for s in schedules
    ]

@router.put("/{schedule_id}/reschedule")
async def reschedule(
    schedule_id: str,
    request: RescheduleRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Yeniden zamanla"""
    from database import schedules_collection
    
    schedule_doc = await schedules_collection.find_one({"id": schedule_id})
    if not schedule_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Zamanlama bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        schedule_doc["workspace_id"], current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    schedule = await SchedulingService.reschedule(schedule_id, request.new_time)
    
    return {
        "id": schedule.id,
        "scheduled_at": schedule.scheduled_at,
        "status": schedule.status
    }

@router.delete("/{schedule_id}")
async def cancel_schedule(
    schedule_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Zamanlama iptal et"""
    from database import schedules_collection
    
    schedule_doc = await schedules_collection.find_one({"id": schedule_id})
    if not schedule_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Zamanlama bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        schedule_doc["workspace_id"], current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    success = await SchedulingService.cancel_schedule(schedule_id)
    
    return {"status": "success" if success else "failed"}

@router.get("/logs")
async def get_publish_logs(
    workspace_id: str,
    account_id: Optional[str] = None,
    log_status: Optional[str] = None,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user)
):
    """Yayın loglarını getir"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    logs = await PublishingService.get_publish_logs(
        workspace_id, account_id, log_status, limit
    )
    
    return [
        {
            "id": log.id,
            "post_id": log.post_id,
            "account_id": log.account_id,
            "platform": log.platform,
            "platform_post_id": log.platform_post_id,
            "platform_post_url": log.platform_post_url,
            "status": log.status,
            "error_message": log.error_message,
            "published_at": log.published_at
        }
        for log in logs
    ]

@router.post("/run-publish-cycle")
async def run_publish_cycle(
    current_user: User = Depends(get_current_active_user)
):
    """Yayınlama döngüsü çalıştır (tüm bekleyen zamanlamalar)"""
    results = await PublishingService.run_publish_cycle()
    return results
