"""Platform integration management routes"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from database import get_db
from models import (
    PlatformIntegration, PlatformIntegrationCreate, PlatformIntegrationResponse,
    Platform, IntegrationScope, OAuthVersion
)
from services.encryption_service import encryption_service
from auth import get_current_active_user
import httpx

router = APIRouter(prefix="/api/admin/integrations", tags=["Platform Integrations"])

@router.get("", response_model=List[PlatformIntegrationResponse])
async def list_integrations(
    platform: Optional[str] = None,
    scope: Optional[str] = None,
    scope_id: Optional[str] = None,
    include_inactive: bool = False,
    current_user: dict = Depends(get_current_active_user)
):
    """List all platform integrations with masked secrets"""
    db = get_db()
    
    query = {}
    if platform:
        query["platform_type"] = platform
    if scope:
        query["scope"] = scope
    if scope_id:
        query["scope_id"] = scope_id
    if not include_inactive:
        query["is_active"] = True
    
    integrations = await db.platform_integrations.find(query, {"_id": 0}).to_list(1000)
    
    # Convert to response models with masked secrets
    responses = []
    for integration in integrations:
        encrypted_creds = integration.get("encrypted_credentials", {})
        responses.append(PlatformIntegrationResponse(
            id=integration["id"],
            platform_type=integration["platform_type"],
            display_name=integration["display_name"],
            oauth_version=integration["oauth_version"],
            scope=integration["scope"],
            scope_id=integration.get("scope_id"),
            is_active=integration["is_active"],
            is_configured=integration["is_configured"],
            test_status=integration.get("test_status"),
            test_message=integration.get("test_message"),
            last_tested_at=integration.get("last_tested_at"),
            redirect_uri=integration.get("redirect_uri"),
            callback_url=integration.get("callback_url"),
            scopes=integration.get("scopes", []),
            has_api_key="api_key" in encrypted_creds,
            has_api_secret="api_secret" in encrypted_creds,
            has_client_id="client_id" in encrypted_creds,
            has_client_secret="client_secret" in encrypted_creds,
            has_access_token="access_token" in encrypted_creds,
            created_at=integration["created_at"],
            updated_at=integration["updated_at"]
        ))
    
    return responses

@router.post("", response_model=PlatformIntegrationResponse)
async def create_or_update_integration(
    integration_data: PlatformIntegrationCreate,
    current_user: dict = Depends(get_current_active_user)
):
    """Create or update platform integration"""
    db = get_db()
    
    # Check if integration already exists for this platform + scope + scope_id
    existing = await db.platform_integrations.find_one({
        "platform_type": integration_data.platform_type.value,
        "scope": integration_data.scope.value,
        "scope_id": integration_data.scope_id
    }, {"_id": 0})
    
    # Prepare credentials for encryption
    credentials_to_encrypt = {}
    if integration_data.api_key:
        credentials_to_encrypt["api_key"] = integration_data.api_key
    if integration_data.api_secret:
        credentials_to_encrypt["api_secret"] = integration_data.api_secret
    if integration_data.client_id:
        credentials_to_encrypt["client_id"] = integration_data.client_id
    if integration_data.client_secret:
        credentials_to_encrypt["client_secret"] = integration_data.client_secret
    if integration_data.access_token:
        credentials_to_encrypt["access_token"] = integration_data.access_token
    if integration_data.access_token_secret:
        credentials_to_encrypt["access_token_secret"] = integration_data.access_token_secret
    if integration_data.refresh_token:
        credentials_to_encrypt["refresh_token"] = integration_data.refresh_token
    if integration_data.bearer_token:
        credentials_to_encrypt["bearer_token"] = integration_data.bearer_token
    
    # Encrypt credentials
    encrypted_credentials = encryption_service.encrypt_credentials(credentials_to_encrypt)
    
    if existing:
        # Update existing
        update_data = {
            "display_name": integration_data.display_name,
            "oauth_version": integration_data.oauth_version.value,
            "redirect_uri": integration_data.redirect_uri,
            "callback_url": integration_data.callback_url,
            "scopes": integration_data.scopes,
            "is_active": integration_data.is_active,
            "is_configured": bool(credentials_to_encrypt),
            "custom_settings": integration_data.custom_settings,
            "updated_at": datetime.now(timezone.utc)
        }
        
        # Merge encrypted credentials (keep old ones if not provided)
        if encrypted_credentials:
            existing_encrypted = existing.get("encrypted_credentials", {})
            existing_encrypted.update(encrypted_credentials)
            update_data["encrypted_credentials"] = existing_encrypted
        
        await db.platform_integrations.update_one(
            {"id": existing["id"]},
            {"$set": update_data}
        )
        
        updated = await db.platform_integrations.find_one({"id": existing["id"]}, {"_id": 0})
        integration_id = existing["id"]
    else:
        # Create new
        new_integration = PlatformIntegration(
            platform_type=integration_data.platform_type,
            display_name=integration_data.display_name,
            oauth_version=integration_data.oauth_version,
            redirect_uri=integration_data.redirect_uri,
            callback_url=integration_data.callback_url,
            scopes=integration_data.scopes,
            scope=integration_data.scope,
            scope_id=integration_data.scope_id,
            is_active=integration_data.is_active,
            is_configured=bool(credentials_to_encrypt),
            custom_settings=integration_data.custom_settings,
            encrypted_credentials=encrypted_credentials,
            created_by=current_user.id
        )
        
        await db.platform_integrations.insert_one(new_integration.dict())
        updated = await db.platform_integrations.find_one({"id": new_integration.id}, {"_id": 0})
    # Return masked response
    encrypted_creds = updated.get("encrypted_credentials", {})
    return PlatformIntegrationResponse(
        id=updated["id"],
        platform_type=updated["platform_type"],
        display_name=updated["display_name"],
        oauth_version=updated["oauth_version"],
        scope=updated["scope"],
        scope_id=updated.get("scope_id"),
        is_active=updated["is_active"],
        is_configured=updated["is_configured"],
        test_status=updated.get("test_status"),
        test_message=updated.get("test_message"),
        last_tested_at=updated.get("last_tested_at"),
        redirect_uri=updated.get("redirect_uri"),
        callback_url=updated.get("callback_url"),
        scopes=updated.get("scopes", []),
        has_api_key="api_key" in encrypted_creds,
        has_api_secret="api_secret" in encrypted_creds,
        has_client_id="client_id" in encrypted_creds,
        has_client_secret="client_secret" in encrypted_creds,
        has_access_token="access_token" in encrypted_creds,
        created_at=updated["created_at"],
        updated_at=updated["updated_at"]
    )

@router.post("/{integration_id}/test")
async def test_integration(
    integration_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Test platform integration connection"""
    db = get_db()
    
    integration = await db.platform_integrations.find_one({"id": integration_id}, {"_id": 0})
    if not integration:
        raise HTTPException(status_code=404, detail="Entegrasyon bulunamadı")
    
    # Decrypt credentials
    try:
        encrypted_creds = integration.get("encrypted_credentials", {})
        credentials = encryption_service.decrypt_credentials(encrypted_creds)
    except Exception as e:
        return {
            "success": False,
            "message": f"Credential şifre çözme hatası: {str(e)}"
        }
    
    platform = integration["platform_type"]
    oauth_version = integration.get("oauth_version", "2.0")
    
    # Platform-specific test logic
    test_result = await _test_platform_connection(platform, oauth_version, credentials)
    
    # Update integration test status
    await db.platform_integrations.update_one(
        {"id": integration_id},
        {"$set": {
            "test_status": "success" if test_result["success"] else "failed",
            "test_message": test_result["message"],
            "last_tested_at": datetime.now(timezone.utc)
        }}
    )
    
    return test_result

@router.patch("/{integration_id}/toggle")
async def toggle_integration(
    integration_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Activate or deactivate integration"""
    db = get_db()
    
    integration = await db.platform_integrations.find_one({"id": integration_id}, {"_id": 0})
    if not integration:
        raise HTTPException(status_code=404, detail="Entegrasyon bulunamadı")
    
    new_status = not integration["is_active"]
    
    await db.platform_integrations.update_one(
        {"id": integration_id},
        {"$set": {
            "is_active": new_status,
            "updated_at": datetime.now(timezone.utc)
        }}
    )
    
    return {
        "success": True,
        "is_active": new_status,
        "message": f"Entegrasyon {'aktif' if new_status else 'pasif'} edildi"
    }

@router.delete("/{integration_id}")
async def delete_integration(
    integration_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Delete platform integration"""
    db = get_db()
    
    result = await db.platform_integrations.delete_one({"id": integration_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Entegrasyon bulunamadı")
    
    return {
        "success": True,
        "message": "Entegrasyon silindi"
    }

# ============== HELPER FUNCTIONS ==============

async def _test_platform_connection(platform: str, oauth_version: str, credentials: Dict) -> Dict:
    """Test connection to platform API"""
    
    if platform == "x":
        return await _test_x_connection(oauth_version, credentials)
    elif platform == "instagram":
        return await _test_instagram_connection(credentials)
    elif platform == "tiktok":
        return await _test_tiktok_connection(credentials)
    elif platform == "facebook":
        return await _test_facebook_connection(credentials)
    else:
        return {
            "success": False,
            "message": f"Platform {platform} test desteği henüz eklenmedi"
        }

async def _test_x_connection(oauth_version: str, credentials: Dict) -> Dict:
    """Test X (Twitter) API connection"""
    try:
        if oauth_version == "2.0":
            bearer_token = credentials.get("bearer_token") or credentials.get("access_token")
            if not bearer_token:
                return {"success": False, "message": "Bearer token bulunamadı"}
            
            # Test with Twitter API v2 user lookup
            url = "https://api.twitter.com/2/users/me"
            headers = {"Authorization": f"Bearer {bearer_token}"}
            
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(url, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    username = data.get("data", {}).get("username", "Unknown")
                    return {
                        "success": True,
                        "message": f"✅ X bağlantısı başarılı (@{username})"
                    }
                else:
                    return {
                        "success": False,
                        "message": f"X API hatası: {response.status_code} - {response.text[:200]}"
                    }
        else:
            return {
                "success": False,
                "message": "OAuth 1.0a test desteği için tweepy kütüphanesi gerekiyor"
            }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Bağlantı hatası: {str(e)}"
        }

async def _test_instagram_connection(credentials: Dict) -> Dict:
    """Test Instagram Graph API connection"""
    try:
        access_token = credentials.get("access_token")
        if not access_token:
            return {"success": False, "message": "Access token bulunamadı"}
        
        # Test with Instagram Graph API me endpoint
        url = "https://graph.instagram.com/me"
        params = {"fields": "id,username", "access_token": access_token}
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                username = data.get("username", "Unknown")
                return {
                    "success": True,
                    "message": f"✅ Instagram bağlantısı başarılı (@{username})"
                }
            else:
                return {
                    "success": False,
                    "message": f"Instagram API hatası: {response.status_code} - {response.text[:200]}"
                }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Bağlantı hatası: {str(e)}"
        }

async def _test_tiktok_connection(credentials: Dict) -> Dict:
    """Test TikTok API connection"""
    try:
        access_token = credentials.get("access_token")
        if not access_token:
            return {"success": False, "message": "Access token bulunamadı"}
        
        # TikTok API test endpoint
        url = "https://open.tiktokapis.com/v2/user/info/"
        headers = {"Authorization": f"Bearer {access_token}"}
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                username = data.get("data", {}).get("user", {}).get("display_name", "Unknown")
                return {
                    "success": True,
                    "message": f"✅ TikTok bağlantısı başarılı ({username})"
                }
            else:
                return {
                    "success": False,
                    "message": f"TikTok API hatası: {response.status_code} - {response.text[:200]}"
                }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Bağlantı hatası: {str(e)}"
        }

async def _test_facebook_connection(credentials: Dict) -> Dict:
    """Test Facebook Graph API connection"""
    try:
        access_token = credentials.get("access_token")
        if not access_token:
            return {"success": False, "message": "Access token bulunamadı"}
        
        # Test with Facebook Graph API me endpoint
        url = "https://graph.facebook.com/v18.0/me"
        params = {"fields": "id,name", "access_token": access_token}
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                name = data.get("name", "Unknown")
                return {
                    "success": True,
                    "message": f"✅ Facebook bağlantısı başarılı ({name})"
                }
            else:
                return {
                    "success": False,
                    "message": f"Facebook API hatası: {response.status_code} - {response.text[:200]}"
                }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Bağlantı hatası: {str(e)}"
        }

@router.get("/{integration_id}/credentials")
async def get_integration_credentials(
    integration_id: str,
    show_secrets: bool = False,
    current_user: dict = Depends(get_current_active_user)
):
    """Get integration credentials (masked by default)"""
    db = get_db()
    
    # Only superadmin can view secrets
    if show_secrets and not current_user.is_superadmin:
        raise HTTPException(status_code=403, detail="Yalnızca admin secret'ları görüntüleyebilir")
    
    integration = await db.platform_integrations.find_one({"id": integration_id}, {"_id": 0})
    if not integration:
        raise HTTPException(status_code=404, detail="Entegrasyon bulunamadı")
    
    encrypted_creds = integration.get("encrypted_credentials", {})
    
    if show_secrets:
        # Decrypt and return actual values
        try:
            decrypted = encryption_service.decrypt_credentials(encrypted_creds)
            return {"credentials": decrypted}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Şifre çözme hatası: {str(e)}")
    else:
        # Return masked values
        masked = {}
        for key in encrypted_creds.keys():
            # Show first 4 chars + masked rest
            try:
                decrypted_val = encryption_service.decrypt_string(encrypted_creds[key])
                masked[key] = encryption_service.mask_secret(decrypted_val, visible_chars=4)
            except Exception:
                masked[key] = "••••••••"
        
        return {"credentials": masked}
