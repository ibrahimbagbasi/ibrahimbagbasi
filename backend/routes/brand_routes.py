"""SignalForge - Brand & Account Routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Optional
from pydantic import BaseModel

from models import User, BrandCreate, ConnectedAccountCreate, Platform
from auth import get_current_active_user
from services import BrandService, AccountService, WorkspaceService

router = APIRouter(prefix="/api/brands", tags=["Brands & Accounts"])

@router.post("")
async def create_brand(
    brand_data: BrandCreate,
    current_user: User = Depends(get_current_active_user)
):
    """Marka oluştur"""
    has_access = await WorkspaceService.check_user_access(
        brand_data.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Çalışma alanına erişim yetkiniz yok"
        )
    
    brand = await BrandService.create_brand(brand_data)
    
    return {
        "id": brand.id,
        "name": brand.name,
        "niche": brand.niche,
        "target_audience": brand.target_audience,
        "primary_language": brand.primary_language,
        "region": brand.region,
        "created_at": brand.created_at
    }

@router.get("")
async def list_brands(
    workspace_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Markaları listele"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    brands = await BrandService.get_workspace_brands(workspace_id)
    
    return [
        {
            "id": b.id,
            "name": b.name,
            "niche": b.niche,
            "target_audience": b.target_audience,
            "primary_language": b.primary_language,
            "region": b.region,
            "image_style": b.image_style,
            "voice_style": b.voice_style,
            "is_active": b.is_active
        }
        for b in brands
    ]

@router.get("/{brand_id}")
async def get_brand(
    brand_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Marka detayı"""
    brand = await BrandService.get_brand(brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marka bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        brand.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    return brand

@router.put("/{brand_id}")
async def update_brand(
    brand_id: str,
    update_data: dict,
    current_user: User = Depends(get_current_active_user)
):
    """Marka güncelle"""
    brand = await BrandService.get_brand(brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marka bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        brand.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    updated = await BrandService.update_brand(brand_id, update_data)
    return {"status": "success", "brand_id": updated.id}

# ===== ACCOUNT ROUTES =====

@router.post("/{brand_id}/accounts")
async def create_account(
    brand_id: str,
    account_data: ConnectedAccountCreate,
    current_user: User = Depends(get_current_active_user)
):
    """Hesap oluştur"""
    brand = await BrandService.get_brand(brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marka bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        brand.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    # Ensure brand_id matches
    account_data.brand_id = brand_id
    
    account = await AccountService.create_account(account_data, brand.workspace_id)
    
    return {
        "id": account.id,
        "platform": account.platform,
        "account_name": account.account_name,
        "account_username": account.account_username,
        "is_connected": account.is_connected,
        "connection_status": account.connection_status
    }

@router.get("/{brand_id}/accounts")
async def list_brand_accounts(
    brand_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Marka hesaplarını listele"""
    brand = await BrandService.get_brand(brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marka bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        brand.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    accounts = await AccountService.get_brand_accounts(brand_id)
    
    return [
        {
            "id": a.id,
            "platform": a.platform,
            "account_name": a.account_name,
            "account_username": a.account_username,
            "automation_mode": a.automation_mode,
            "is_connected": a.is_connected,
            "connection_status": a.connection_status,
            "posting_frequency_max": a.posting_frequency_max
        }
        for a in accounts
    ]

@router.get("/accounts/{account_id}")
async def get_account(
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Hesap detayı"""
    account = await AccountService.get_account(account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hesap bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        account.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    # Don't return tokens
    return {
        "id": account.id,
        "brand_id": account.brand_id,
        "platform": account.platform,
        "account_name": account.account_name,
        "account_username": account.account_username,
        "niche": account.niche,
        "target_audience": account.target_audience,
        "country": account.country,
        "language": account.language,
        "timezone": account.timezone,
        "automation_mode": account.automation_mode,
        "posting_frequency_max": account.posting_frequency_max,
        "posting_windows": [w.model_dump() for w in account.posting_windows],
        "quiet_hours_start": account.quiet_hours_start,
        "quiet_hours_end": account.quiet_hours_end,
        "risk_tolerance": account.risk_tolerance,
        "approved_categories": account.approved_categories,
        "default_hashtag_count": account.default_hashtag_count,
        "thread_enabled": account.thread_enabled,
        "is_connected": account.is_connected,
        "connection_status": account.connection_status,
        "last_sync_at": account.last_sync_at
    }

@router.put("/accounts/{account_id}")
async def update_account(
    account_id: str,
    update_data: dict,
    current_user: User = Depends(get_current_active_user)
):
    """Hesap güncelle"""
    account = await AccountService.get_account(account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hesap bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        account.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    # Filter out sensitive fields
    sensitive_fields = ["access_token", "refresh_token", "access_token_encrypted", "refresh_token_encrypted"]
    filtered_data = {k: v for k, v in update_data.items() if k not in sensitive_fields}
    
    updated = await AccountService.update_account(account_id, filtered_data)
    return {"status": "success", "account_id": updated.id}

@router.post("/accounts/{account_id}/mock-connect")
async def mock_connect_account(
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Hesabı mock olarak bağla (test için)"""
    account = await AccountService.get_account(account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hesap bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        account.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    # Mock connection
    updated = await AccountService.connect_account(
        account_id,
        access_token="mock_token_" + account_id[:8],
        refresh_token="mock_refresh_" + account_id[:8]
    )
    
    return {
        "status": "success",
        "message": "Hesap mock olarak bağlandı (gerçek API entegrasyonu yapılandırılmamış)",
        "is_connected": updated.is_connected,
        "connection_status": updated.connection_status
    }

@router.post("/accounts/{account_id}/disconnect")
async def disconnect_account(
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Hesap bağlantısını kes"""
    account = await AccountService.get_account(account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hesap bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        account.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    updated = await AccountService.disconnect_account(account_id)
    
    return {
        "status": "success",
        "is_connected": updated.is_connected,
        "connection_status": updated.connection_status
    }

@router.delete("/accounts/{account_id}")
async def delete_account(
    account_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Hesap sil"""
    account = await AccountService.get_account(account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hesap bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        account.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    await AccountService.delete_account(account_id)
    return {"status": "success"}

# Workspace-level account listing
@router.get("/workspace/{workspace_id}/accounts")
async def list_workspace_accounts(
    workspace_id: str,
    platform: Optional[str] = None,
    current_user: User = Depends(get_current_active_user)
):
    """Workspace hesaplarını listele"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    platform_filter = Platform(platform) if platform else None
    accounts = await AccountService.get_workspace_accounts(workspace_id, platform_filter)
    
    return [
        {
            "id": a.id,
            "brand_id": a.brand_id,
            "platform": a.platform,
            "account_name": a.account_name,
            "account_username": a.account_username,
            "automation_mode": a.automation_mode,
            "is_connected": a.is_connected,
            "connection_status": a.connection_status
        }
        for a in accounts
    ]
