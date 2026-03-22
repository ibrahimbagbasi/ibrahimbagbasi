"""SignalForge - Scheduling & Publishing Service"""
import os
from datetime import datetime, timedelta, timezone
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

from database import (
    schedules_collection, publish_logs_collection, 
    generated_posts_collection, connected_accounts_collection
)
from models import (
    Schedule, ScheduleBase, PublishLog, GeneratedPost, 
    ConnectedAccount, Platform, ItemStatus, AutomationMode,
    generate_uuid
)
from services.platform_publisher import platform_publisher

load_dotenv()


class SchedulingService:
    """Zamanlama servisi"""
    
    @staticmethod
    async def create_schedule(
        post_id: str,
        account_id: str,
        workspace_id: str,
        scheduled_at: datetime,
        priority: int = 5
    ) -> Schedule:
        """Yeni zamanlama oluştur"""
        # Validate post exists
        post = await generated_posts_collection.find_one({"id": post_id})
        if not post:
            raise ValueError("Post bulunamadı")
        
        # Validate account exists
        account = await connected_accounts_collection.find_one({"id": account_id})
        if not account:
            raise ValueError("Hesap bulunamadı")
        
        # Check posting windows
        account_obj = ConnectedAccount(**account)
        if not SchedulingService._is_valid_posting_time(account_obj, scheduled_at):
            # Adjust to next valid time
            scheduled_at = SchedulingService._get_next_valid_time(account_obj, scheduled_at)
        
        schedule = Schedule(
            id=generate_uuid(),
            post_id=post_id,
            account_id=account_id,
            workspace_id=workspace_id,
            scheduled_at=scheduled_at,
            priority=priority,
            status="pending"
        )
        
        await schedules_collection.insert_one(schedule.model_dump())
        
        # Update post status
        await generated_posts_collection.update_one(
            {"id": post_id},
            {"$set": {"status": ItemStatus.SCHEDULED.value, "scheduled_at": scheduled_at}}
        )
        
        return schedule
    
    @staticmethod
    def _is_valid_posting_time(account: ConnectedAccount, dt: datetime) -> bool:
        """Geçerli paylaşım zamanı mı kontrol et"""
        hour = dt.hour
        weekday = dt.weekday()
        
        # Check quiet hours
        if account.quiet_hours_start <= hour or hour < account.quiet_hours_end:
            if account.quiet_hours_start > account.quiet_hours_end:  # Overnight quiet hours
                return False
        
        # Check posting windows
        for window in account.posting_windows:
            if weekday in window.days:
                if window.start_hour <= hour < window.end_hour:
                    return True
        
        return False
    
    @staticmethod
    def _get_next_valid_time(account: ConnectedAccount, dt: datetime) -> datetime:
        """Sonraki geçerli zamanı bul"""
        # Simple implementation: try next hours until valid
        for _ in range(48):  # Max 48 hours ahead
            dt = dt + timedelta(hours=1)
            if SchedulingService._is_valid_posting_time(account, dt):
                return dt
        return dt  # Fallback
    
    @staticmethod
    async def get_pending_schedules(
        workspace_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Schedule]:
        """Bekleyen zamanlamaları getir"""
        query = {"status": "pending"}
        if workspace_id:
            query["workspace_id"] = workspace_id
        
        docs = await schedules_collection.find(query).sort(
            "scheduled_at", 1
        ).limit(limit).to_list(limit)
        
        return [Schedule(**d) for d in docs]
    
    @staticmethod
    async def get_due_schedules() -> List[Schedule]:
        """Yayınlanması gereken zamanlamaları getir"""
        now = datetime.utcnow()
        
        docs = await schedules_collection.find({
            "status": "pending",
            "scheduled_at": {"$lte": now}
        }).sort([("priority", -1), ("scheduled_at", 1)]).to_list(50)
        
        return [Schedule(**d) for d in docs]
    
    @staticmethod
    async def update_schedule_status(
        schedule_id: str,
        status: str,
        error: Optional[str] = None
    ) -> Schedule:
        """Zamanlama durumu güncelle"""
        update = {
            "status": status,
            "updated_at": datetime.utcnow()
        }
        if error:
            update["last_error"] = error
            # Increment retry count if failed
            if status == "failed":
                await schedules_collection.update_one(
                    {"id": schedule_id},
                    {"$inc": {"retry_count": 1}}
                )
        
        await schedules_collection.update_one(
            {"id": schedule_id},
            {"$set": update}
        )
        
        doc = await schedules_collection.find_one({"id": schedule_id})
        return Schedule(**doc)
    
    @staticmethod
    async def cancel_schedule(schedule_id: str) -> bool:
        """Zamanlama iptal et"""
        result = await schedules_collection.update_one(
            {"id": schedule_id, "status": "pending"},
            {"$set": {"status": "cancelled", "updated_at": datetime.utcnow()}}
        )
        return result.modified_count > 0
    
    @staticmethod
    async def reschedule(
        schedule_id: str,
        new_time: datetime
    ) -> Schedule:
        """Yeniden zamanla"""
        await schedules_collection.update_one(
            {"id": schedule_id},
            {
                "$set": {
                    "scheduled_at": new_time,
                    "status": "pending",
                    "updated_at": datetime.utcnow()
                }
            }
        )
        doc = await schedules_collection.find_one({"id": schedule_id})
        return Schedule(**doc)
    
    @staticmethod
    async def auto_schedule_post(
        post_id: str,
        account_id: str,
        workspace_id: str
    ) -> Schedule:
        """Otomatik en uygun zamana zamanla"""
        account_doc = await connected_accounts_collection.find_one({"id": account_id})
        account = ConnectedAccount(**account_doc)
        
        # Find optimal time
        # Simple implementation: next valid hour
        scheduled_at = SchedulingService._get_next_valid_time(
            account,
            datetime.utcnow() + timedelta(minutes=15)
        )
        
        return await SchedulingService.create_schedule(
            post_id, account_id, workspace_id, scheduled_at
        )
    
    @staticmethod
    async def get_schedule_queue(
        workspace_id: str,
        account_id: Optional[str] = None,
        days_ahead: int = 7
    ) -> List[Schedule]:
        """Zamanlama kuyruğunu getir"""
        query = {
            "workspace_id": workspace_id,
            "status": "pending",
            "scheduled_at": {"$lte": datetime.utcnow() + timedelta(days=days_ahead)}
        }
        if account_id:
            query["account_id"] = account_id
        
        docs = await schedules_collection.find(query).sort(
            "scheduled_at", 1
        ).to_list(200)
        
        return [Schedule(**d) for d in docs]


class PublishingService:
    """Yayınlama servisi"""
    
    @staticmethod
    async def publish_to_x(
        post: GeneratedPost,
        account: ConnectedAccount
    ) -> PublishLog:
        """X (Twitter) platformuna yayınla - uses new platform_publisher"""
        
        # Check if account is connected
        if not account.is_connected:
            return await PublishingService._create_publish_log(
                post, account, "failed",
                error="Hesap bağlı değil"
            )
        
        try:
            # Use new platform publisher abstraction
            content = {
                "main_text": post.main_text,
                "media_urls": [],  # Add media URLs if available
                "thread_posts": post.thread_posts if post.post_type == "thread" else []
            }
            
            result = await platform_publisher.publish(
                platform=Platform.X,
                content=content,
                account_id=account.id,
                brand_id=account.brand_id,
                workspace_id=account.workspace_id,
                mock_mode=False  # Will auto-fallback to mock if no credentials
            )
            
            if result.get("success"):
                return await PublishingService._create_publish_log(
                    post, account, "success",
                    platform_post_id=result.get("platform_post_id"),
                    platform_post_url=result.get("platform_post_url"),
                    response_data=result
                )
            else:
                return await PublishingService._create_publish_log(
                    post, account, "failed",
                    error=result.get("error", "Bilinmeyen hata")
                )
            
        except Exception as e:
            return await PublishingService._create_publish_log(
                post, account, "failed",
                error=str(e)
            )
    
    @staticmethod
    async def _create_publish_log(
        post: GeneratedPost,
        account: ConnectedAccount,
        status: str,
        platform_post_id: Optional[str] = None,
        platform_post_url: Optional[str] = None,
        error: Optional[str] = None,
        response_data: Optional[Dict] = None
    ) -> PublishLog:
        """Yayın logu oluştur"""
        log = PublishLog(
            id=generate_uuid(),
            schedule_id="direct",  # Will be updated if from schedule
            post_id=post.id,
            account_id=account.id,
            workspace_id=post.workspace_id,
            platform=post.platform,
            platform_post_id=platform_post_id,
            platform_post_url=platform_post_url,
            status=status,
            error_message=error,
            response_data=response_data or {}
        )
        
        await publish_logs_collection.insert_one(log.model_dump())
        
        # Update post status
        new_status = ItemStatus.PUBLISHED if status == "success" else ItemStatus.FAILED
        await generated_posts_collection.update_one(
            {"id": post.id},
            {
                "$set": {
                    "status": new_status.value,
                    "published_at": datetime.utcnow() if status == "success" else None,
                    "platform_post_id": platform_post_id
                }
            }
        )
        
        return log
    
    @staticmethod
    async def process_schedule(schedule: Schedule) -> PublishLog:
        """Zamanlanmış postu işle"""
        # Get post and account
        post_doc = await generated_posts_collection.find_one({"id": schedule.post_id})
        account_doc = await connected_accounts_collection.find_one({"id": schedule.account_id})
        
        if not post_doc or not account_doc:
            await SchedulingService.update_schedule_status(
                schedule.id, "failed", "Post veya hesap bulunamadı"
            )
            raise ValueError("Post veya hesap bulunamadı")
        
        post = GeneratedPost(**post_doc)
        account = ConnectedAccount(**account_doc)
        
        # Mark schedule as processing
        await SchedulingService.update_schedule_status(schedule.id, "processing")
        
        # Publish based on platform
        if post.platform == Platform.X:
            log = await PublishingService.publish_to_x(post, account)
        else:
            # Other platforms not yet implemented
            log = await PublishingService._create_publish_log(
                post, account, "failed",
                error=f"{post.platform.value} platformu henüz desteklenmiyor"
            )
        
        # Update schedule status
        if log.status == "success":
            await SchedulingService.update_schedule_status(schedule.id, "completed")
        else:
            await SchedulingService.update_schedule_status(
                schedule.id, "failed", log.error_message
            )
        
        # Update log with schedule ID
        await publish_logs_collection.update_one(
            {"id": log.id},
            {"$set": {"schedule_id": schedule.id}}
        )
        
        return log
    
    @staticmethod
    async def get_publish_logs(
        workspace_id: str,
        account_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[PublishLog]:
        """Yayın loglarını getir"""
        query = {"workspace_id": workspace_id}
        if account_id:
            query["account_id"] = account_id
        if status:
            query["status"] = status
        
        docs = await publish_logs_collection.find(query).sort(
            "published_at", -1
        ).limit(limit).to_list(limit)
        
        return [PublishLog(**d) for d in docs]
    
    @staticmethod
    async def run_publish_cycle() -> Dict[str, int]:
        """Yayınlama döngüsü çalıştır"""
        due_schedules = await SchedulingService.get_due_schedules()
        
        results = {"processed": 0, "success": 0, "failed": 0}
        
        for schedule in due_schedules:
            try:
                log = await PublishingService.process_schedule(schedule)
                results["processed"] += 1
                if log.status == "success":
                    results["success"] += 1
                else:
                    results["failed"] += 1
            except Exception as e:
                print(f"Publish error for schedule {schedule.id}: {e}")
                results["failed"] += 1
        
        return results
