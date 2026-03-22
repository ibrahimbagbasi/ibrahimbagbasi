"""Dynamic OAuth routes for all platforms"""
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from typing import Optional
from datetime import datetime, timezone
from database import get_db
from models import Platform, OAuthVersion
from services.encryption_service import encryption_service
from services.integration_resolver import integration_resolver
import httpx
import secrets
import urllib.parse

router = APIRouter(prefix="/api/oauth", tags=["OAuth"])

# In-memory state storage (in production, use Redis or DB)
oauth_states = {}

@router.get("/{platform}/authorize")
async def oauth_authorize(
    platform: str,
    scope_type: str = "system",
    scope_id: Optional[str] = None,
    redirect_after: Optional[str] = None
):
    """
    Start OAuth flow for any platform
    Dynamically uses credentials from database
    """
    db = get_db()
    
    # Validate platform
    try:
        platform_enum = Platform(platform)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Geçersiz platform: {platform}")
    
    # Find integration config
    query = {
        "platform_type": platform,
        "scope": scope_type
    }
    if scope_id:
        query["scope_id"] = scope_id
    
    integration = await db.platform_integrations.find_one(query, {"_id": 0})
    
    if not integration or not integration.get("is_configured"):
        raise HTTPException(
            status_code=404,
            detail=f"{platform} entegrasyonu yapılandırılmamış. Lütfen önce Admin panelinden credentials girin."
        )
    
    # Decrypt credentials
    try:
        encrypted_creds = integration.get("encrypted_credentials", {})
        credentials = encryption_service.decrypt_credentials(encrypted_creds)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Credential hatası: {str(e)}")
    
    oauth_version = integration.get("oauth_version", "2.0")
    
    # Generate state for CSRF protection
    state = secrets.token_urlsafe(32)
    oauth_states[state] = {
        "platform": platform,
        "integration_id": integration["id"],
        "redirect_after": redirect_after,
        "created_at": datetime.now(timezone.utc)
    }
    
    # Build authorize URL based on platform
    if platform == "x":
        authorize_url = _build_x_authorize_url(credentials, integration, state, oauth_version)
    elif platform == "instagram":
        authorize_url = _build_instagram_authorize_url(credentials, integration, state)
    elif platform == "tiktok":
        authorize_url = _build_tiktok_authorize_url(credentials, integration, state)
    elif platform == "facebook":
        authorize_url = _build_facebook_authorize_url(credentials, integration, state)
    else:
        raise HTTPException(status_code=400, detail=f"Platform {platform} OAuth desteği henüz eklenmedi")
    
    return RedirectResponse(url=authorize_url)

@router.get("/{platform}/callback")
async def oauth_callback(
    platform: str,
    code: Optional[str] = None,
    state: Optional[str] = None,
    oauth_token: Optional[str] = None,
    oauth_verifier: Optional[str] = None,
    error: Optional[str] = None,
    error_description: Optional[str] = None
):
    """
    OAuth callback handler for all platforms
    Exchanges code for tokens and stores encrypted
    """
    
    # Check for errors
    if error:
        raise HTTPException(status_code=400, detail=f"OAuth hatası: {error} - {error_description}")
    
    # Verify state
    if state and state not in oauth_states:
        raise HTTPException(status_code=400, detail="Geçersiz OAuth state")
    
    state_data = oauth_states.get(state, {})
    integration_id = state_data.get("integration_id")
    
    if not integration_id:
        raise HTTPException(status_code=400, detail="OAuth state bulunamadı")
    
    db = get_db()
    integration = await db.platform_integrations.find_one({"id": integration_id}, {"_id": 0})
    
    if not integration:
        raise HTTPException(status_code=404, detail="Entegrasyon bulunamadı")
    
    # Decrypt credentials
    try:
        encrypted_creds = integration.get("encrypted_credentials", {})
        credentials = encryption_service.decrypt_credentials(encrypted_creds)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Credential hatası: {str(e)}")
    
    # Exchange code for tokens
    if platform == "x":
        tokens = await _exchange_x_code(code, credentials, integration)
    elif platform == "instagram":
        tokens = await _exchange_instagram_code(code, credentials, integration)
    elif platform == "tiktok":
        tokens = await _exchange_tiktok_code(code, credentials, integration)
    elif platform == "facebook":
        tokens = await _exchange_facebook_code(code, credentials, integration)
    else:
        raise HTTPException(status_code=400, detail=f"Platform {platform} callback desteği henüz eklenmedi")
    
    if not tokens.get("success"):
        raise HTTPException(status_code=400, detail=tokens.get("error", "Token exchange başarısız"))
    
    # Encrypt new tokens and update integration
    new_credentials = {**credentials, **tokens.get("tokens", {})}
    encrypted_new = encryption_service.encrypt_credentials(new_credentials)
    
    await db.platform_integrations.update_one(
        {"id": integration_id},
        {"$set": {
            "encrypted_credentials": encrypted_new,
            "is_configured": True,
            "test_status": "success",
            "test_message": "OAuth başarılı",
            "last_tested_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        }}
    )
    
    # Clean up state
    if state:
        oauth_states.pop(state, None)
    
    # Redirect to frontend
    redirect_url = state_data.get("redirect_after") or "/admin/integrations?oauth_success=true"
    return RedirectResponse(url=redirect_url)

# ============== PLATFORM-SPECIFIC HELPERS ==============

def _build_x_authorize_url(credentials: dict, integration: dict, state: str, oauth_version: str) -> str:
    """Build X OAuth authorize URL"""
    if oauth_version == "2.0":
        client_id = credentials.get("client_id")
        redirect_uri = integration.get("redirect_uri") or integration.get("callback_url")
        scopes = " ".join(integration.get("scopes", ["tweet.read", "tweet.write", "users.read"]))
        
        params = {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": scopes,
            "state": state,
            "code_challenge": "challenge",  # For PKCE, implement properly in production
            "code_challenge_method": "plain"
        }
        
        return f"https://twitter.com/i/oauth2/authorize?{urllib.parse.urlencode(params)}"
    else:
        # OAuth 1.0a flow - requires request token first
        return "https://api.twitter.com/oauth/authenticate"  # Simplified

def _build_instagram_authorize_url(credentials: dict, integration: dict, state: str) -> str:
    """Build Instagram OAuth authorize URL"""
    client_id = credentials.get("client_id")
    redirect_uri = integration.get("redirect_uri")
    scopes = ",".join(integration.get("scopes", ["instagram_basic", "instagram_content_publish"]))
    
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scopes,
        "response_type": "code",
        "state": state
    }
    
    return f"https://api.instagram.com/oauth/authorize?{urllib.parse.urlencode(params)}"

def _build_tiktok_authorize_url(credentials: dict, integration: dict, state: str) -> str:
    """Build TikTok OAuth authorize URL"""
    client_key = credentials.get("client_id")
    redirect_uri = integration.get("redirect_uri")
    scopes = ",".join(integration.get("scopes", ["user.info.basic", "video.upload"]))
    
    params = {
        "client_key": client_key,
        "redirect_uri": redirect_uri,
        "scope": scopes,
        "response_type": "code",
        "state": state
    }
    
    return f"https://www.tiktok.com/v2/auth/authorize?{urllib.parse.urlencode(params)}"

def _build_facebook_authorize_url(credentials: dict, integration: dict, state: str) -> str:
    """Build Facebook OAuth authorize URL"""
    client_id = credentials.get("client_id")
    redirect_uri = integration.get("redirect_uri")
    scopes = ",".join(integration.get("scopes", ["pages_manage_posts", "pages_read_engagement"]))
    
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scopes,
        "response_type": "code",
        "state": state
    }
    
    return f"https://www.facebook.com/v18.0/dialog/oauth?{urllib.parse.urlencode(params)}"

async def _exchange_x_code(code: str, credentials: dict, integration: dict) -> dict:
    """Exchange X authorization code for tokens"""
    try:
        url = "https://api.twitter.com/2/oauth2/token"
        
        data = {
            "code": code,
            "grant_type": "authorization_code",
            "client_id": credentials.get("client_id"),
            "redirect_uri": integration.get("redirect_uri"),
            "code_verifier": "challenge"  # Match code_challenge from authorize
        }
        
        # Use client_secret for authentication
        client_secret = credentials.get("client_secret")
        auth = (credentials.get("client_id"), client_secret) if client_secret else None
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(url, data=data, auth=auth)
            
            if response.status_code == 200:
                token_data = response.json()
                return {
                    "success": True,
                    "tokens": {
                        "access_token": token_data.get("access_token"),
                        "refresh_token": token_data.get("refresh_token"),
                        "bearer_token": token_data.get("access_token")
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Token exchange hatası: {response.status_code} - {response.text}"
                }
    
    except Exception as e:
        return {"success": False, "error": f"Token exchange exception: {str(e)}"}

async def _exchange_instagram_code(code: str, credentials: dict, integration: dict) -> dict:
    """Exchange Instagram code for tokens"""
    try:
        url = "https://api.instagram.com/oauth/access_token"
        
        data = {
            "client_id": credentials.get("client_id"),
            "client_secret": credentials.get("client_secret"),
            "grant_type": "authorization_code",
            "redirect_uri": integration.get("redirect_uri"),
            "code": code
        }
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(url, data=data)
            
            if response.status_code == 200:
                token_data = response.json()
                return {
                    "success": True,
                    "tokens": {
                        "access_token": token_data.get("access_token"),
                        "user_id": token_data.get("user_id")
                    }
                }
            else:
                return {"success": False, "error": f"Instagram token hatası: {response.text}"}
    
    except Exception as e:
        return {"success": False, "error": str(e)}

async def _exchange_tiktok_code(code: str, credentials: dict, integration: dict) -> dict:
    """Exchange TikTok code for tokens"""
    try:
        url = "https://open.tiktokapis.com/v2/oauth/token/"
        
        data = {
            "client_key": credentials.get("client_id"),
            "client_secret": credentials.get("client_secret"),
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": integration.get("redirect_uri")
        }
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(url, json=data)
            
            if response.status_code == 200:
                token_data = response.json()
                return {
                    "success": True,
                    "tokens": {
                        "access_token": token_data.get("data", {}).get("access_token"),
                        "refresh_token": token_data.get("data", {}).get("refresh_token")
                    }
                }
            else:
                return {"success": False, "error": f"TikTok token hatası: {response.text}"}
    
    except Exception as e:
        return {"success": False, "error": str(e)}

async def _exchange_facebook_code(code: str, credentials: dict, integration: dict) -> dict:
    """Exchange Facebook code for tokens"""
    try:
        url = "https://graph.facebook.com/v18.0/oauth/access_token"
        
        params = {
            "client_id": credentials.get("client_id"),
            "client_secret": credentials.get("client_secret"),
            "redirect_uri": integration.get("redirect_uri"),
            "code": code
        }
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url, params=params)
            
            if response.status_code == 200:
                token_data = response.json()
                return {
                    "success": True,
                    "tokens": {
                        "access_token": token_data.get("access_token")
                    }
                }
            else:
                return {"success": False, "error": f"Facebook token hatası: {response.text}"}
    
    except Exception as e:
        return {"success": False, "error": str(e)}
