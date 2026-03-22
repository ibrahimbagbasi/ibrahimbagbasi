"""SignalForge - Brand Service"""
from datetime import datetime
from typing import Optional, List, Dict, Any

from database import brands_collection, connected_accounts_collection
from models import (
    Brand, BrandCreate, ConnectedAccount, ConnectedAccountCreate,
    Platform, AutomationMode, generate_uuid
)


class BrandService:
    """Marka yönetim servisi"""
    
    @staticmethod
    async def create_brand(brand_data: BrandCreate) -> Brand:
        """Yeni marka oluştur"""
        brand = Brand(
            id=generate_uuid(),
            workspace_id=brand_data.workspace_id,
            name=brand_data.name,
            description=brand_data.description,
            niche=brand_data.niche,
            target_audience=brand_data.target_audience,
            primary_language=brand_data.primary_language,
            secondary_languages=brand_data.secondary_languages,
            region=brand_data.region,
            voice=brand_data.voice,
            preferred_categories=brand_data.preferred_categories,
            banned_topics=brand_data.banned_topics,
            keyword_targets=brand_data.keyword_targets,
            image_style=brand_data.image_style,
            voice_style=brand_data.voice_style,
            cta_preferences=brand_data.cta_preferences,
            logo_url=brand_data.logo_url,
            watermark_enabled=brand_data.watermark_enabled
        )
        
        await brands_collection.insert_one(brand.model_dump())
        return brand
    
    @staticmethod
    async def get_brand(brand_id: str) -> Optional[Brand]:
        """Marka getir"""
        doc = await brands_collection.find_one({"id": brand_id})
        return Brand(**doc) if doc else None
    
    @staticmethod
    async def get_workspace_brands(workspace_id: str) -> List[Brand]:
        """Workspace markalarını getir"""
        docs = await brands_collection.find(
            {"workspace_id": workspace_id, "is_active": True}
        ).to_list(100)
        return [Brand(**d) for d in docs]
    
    @staticmethod
    async def update_brand(brand_id: str, update_data: Dict[str, Any]) -> Optional[Brand]:
        """Marka güncelle"""
        update_data["updated_at"] = datetime.utcnow()
        await brands_collection.update_one(
            {"id": brand_id},
            {"$set": update_data}
        )
        return await BrandService.get_brand(brand_id)
    
    @staticmethod
    async def delete_brand(brand_id: str) -> bool:
        """Marka sil (soft delete)"""
        result = await brands_collection.update_one(
            {"id": brand_id},
            {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
        )
        return result.modified_count > 0


class AccountService:
    """Bağlı hesap yönetim servisi"""
    
    @staticmethod
    async def create_account(account_data: ConnectedAccountCreate, workspace_id: str) -> ConnectedAccount:
        """Yeni hesap oluştur"""
        account = ConnectedAccount(
            id=generate_uuid(),
            brand_id=account_data.brand_id,
            workspace_id=workspace_id,
            platform=account_data.platform,
            account_name=account_data.account_name,
            account_username=account_data.account_username,
            niche=account_data.niche,
            target_audience=account_data.target_audience,
            country=account_data.country,
            language=account_data.language,
            timezone=account_data.timezone,
            automation_mode=account_data.automation_mode,
            posting_frequency_max=account_data.posting_frequency_max,
            posting_windows=account_data.posting_windows,
            quiet_hours_start=account_data.quiet_hours_start,
            quiet_hours_end=account_data.quiet_hours_end,
            risk_tolerance=account_data.risk_tolerance,
            preferred_sources=account_data.preferred_sources,
            banned_sources=account_data.banned_sources,
            banned_topics=account_data.banned_topics,
            approved_categories=account_data.approved_categories,
            default_cta_style=account_data.default_cta_style,
            default_hashtag_count=account_data.default_hashtag_count,
            thread_enabled=account_data.thread_enabled,
            is_connected=False,  # Will be true after OAuth
            connection_status="pending"
        )
        
        await connected_accounts_collection.insert_one(account.model_dump())
        return account
    
    @staticmethod
    async def get_account(account_id: str) -> Optional[ConnectedAccount]:
        """Hesap getir"""
        doc = await connected_accounts_collection.find_one({"id": account_id})
        return ConnectedAccount(**doc) if doc else None
    
    @staticmethod
    async def get_brand_accounts(brand_id: str) -> List[ConnectedAccount]:
        """Marka hesaplarını getir"""
        docs = await connected_accounts_collection.find(
            {"brand_id": brand_id, "is_active": True}
        ).to_list(50)
        return [ConnectedAccount(**d) for d in docs]
    
    @staticmethod
    async def get_workspace_accounts(
        workspace_id: str,
        platform: Optional[Platform] = None
    ) -> List[ConnectedAccount]:
        """Workspace hesaplarını getir"""
        query = {"workspace_id": workspace_id, "is_active": True}
        if platform:
            query["platform"] = platform.value
        
        docs = await connected_accounts_collection.find(query).to_list(100)
        return [ConnectedAccount(**d) for d in docs]
    
    @staticmethod
    async def update_account(
        account_id: str,
        update_data: Dict[str, Any]
    ) -> Optional[ConnectedAccount]:
        """Hesap güncelle"""
        update_data["updated_at"] = datetime.utcnow()
        await connected_accounts_collection.update_one(
            {"id": account_id},
            {"$set": update_data}
        )
        return await AccountService.get_account(account_id)
    
    @staticmethod
    async def connect_account(
        account_id: str,
        access_token: str,
        refresh_token: Optional[str] = None,
        expires_at: Optional[datetime] = None
    ) -> ConnectedAccount:
        """Hesabı bağla (OAuth sonrası)"""
        # In production, encrypt tokens before storing
        update = {
            "is_connected": True,
            "connection_status": "connected",
            "access_token_encrypted": access_token,  # Should be encrypted
            "refresh_token_encrypted": refresh_token,
            "token_expires_at": expires_at,
            "updated_at": datetime.utcnow()
        }
        
        await connected_accounts_collection.update_one(
            {"id": account_id},
            {"$set": update}
        )
        
        return await AccountService.get_account(account_id)
    
    @staticmethod
    async def disconnect_account(account_id: str) -> ConnectedAccount:
        """Hesap bağlantısını kes"""
        update = {
            "is_connected": False,
            "connection_status": "disconnected",
            "access_token_encrypted": None,
            "refresh_token_encrypted": None,
            "token_expires_at": None,
            "updated_at": datetime.utcnow()
        }
        
        await connected_accounts_collection.update_one(
            {"id": account_id},
            {"$set": update}
        )
        
        return await AccountService.get_account(account_id)
    
    @staticmethod
    async def delete_account(account_id: str) -> bool:
        """Hesap sil (soft delete)"""
        result = await connected_accounts_collection.update_one(
            {"id": account_id},
            {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
        )
        return result.modified_count > 0
    
    @staticmethod
    async def get_accounts_for_publishing(
        workspace_id: str,
        platform: Platform
    ) -> List[ConnectedAccount]:
        """Yayın için uygun hesapları getir"""
        docs = await connected_accounts_collection.find({
            "workspace_id": workspace_id,
            "platform": platform.value,
            "is_active": True,
            "is_connected": True,
            "automation_mode": {"$ne": AutomationMode.MANUAL.value}
        }).to_list(50)
        
        return [ConnectedAccount(**d) for d in docs]
