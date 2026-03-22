"""AI Provider management routes"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Optional, List
from datetime import datetime, timezone
from database import get_db
from models import (
    AIProvider, AIProviderCreate, AIProviderResponse,
    AIProviderType, AIProviderFamily, IntegrationScope,
    AIProviderMapping, AITaskType
)
from services.encryption_service import encryption_service
from services.model_catalog import get_provider_info, get_models_by_provider, get_models_for_provider_type, PROVIDER_CATALOG
from services.model_fetcher import model_fetcher
from auth import get_current_active_user
import httpx

router = APIRouter(prefix="/api/admin/ai-providers", tags=["AI Providers"])

@router.get("", response_model=List[AIProviderResponse])
async def list_ai_providers(
    provider_type: Optional[str] = None,
    scope: Optional[str] = None,
    include_inactive: bool = False,
    current_user: dict = Depends(get_current_active_user)
):
    """List all AI providers with masked secrets"""
    db = get_db()
    
    query = {}
    if provider_type:
        query["provider_type"] = provider_type
    if scope:
        query["scope"] = scope
    if not include_inactive:
        query["is_active"] = True
    
    providers = await db.ai_providers.find(query, {"_id": 0}).to_list(1000)
    
    # Convert to response models
    responses = []
    for provider in providers:
        encrypted_creds = provider.get("encrypted_credentials", {})
        responses.append(AIProviderResponse(
            id=provider["id"],
            provider_type=provider["provider_type"],
            provider_family=provider["provider_family"],
            provider_name=provider["provider_name"],
            model_name=provider["model_name"],
            api_base_url=provider.get("api_base_url"),
            scope=provider["scope"],
            scope_id=provider.get("scope_id"),
            is_active=provider["is_active"],
            is_default=provider["is_default"],
            fallback_provider_id=provider.get("fallback_provider_id"),
            health_status=provider.get("health_status", "unknown"),
            test_status=provider.get("test_status"),
            last_tested_at=provider.get("last_tested_at"),
            last_used_at=provider.get("last_used_at"),
            total_requests=provider.get("total_requests", 0),
            failed_requests=provider.get("failed_requests", 0),
            discovered_models=provider.get("discovered_models", []),
            models_fetched_at=provider.get("models_fetched_at"),
            has_api_key="api_key" in encrypted_creds,
            has_api_secret="api_secret" in encrypted_creds,
            provider_settings=provider.get("provider_settings", {}),
            created_at=provider["created_at"],
            updated_at=provider["updated_at"]
        ))
    
    return responses

# ============== PROVIDER CATALOG ENDPOINTS ==============

@router.get("/catalog")
async def get_provider_catalog():
    """Get full provider catalog with capabilities"""
    catalog = {}
    
    for family, info in PROVIDER_CATALOG.items():
        catalog[family] = {
            "display_name": info["display_name"],
            "logo": info.get("logo", "🤖"),
            "supports_model_fetch": info.get("supports_model_fetch", False),
            "requires_api_key": info.get("requires_api_key", True),
            "default_base_url": info.get("default_base_url", ""),
            "is_self_hosted": info.get("is_self_hosted", False),
            "capabilities": [cap.value for cap in info.get("capabilities", [])]
        }
    
    return catalog

@router.get("/catalog/{provider_family}/models")
async def get_provider_models(
    provider_family: str,
    provider_type: Optional[str] = None
):
    """Get curated model list for a provider, optionally filtered by provider type"""
    if provider_type:
        models = get_models_for_provider_type(provider_family, provider_type)
    else:
        models = get_models_by_provider(provider_family)
    
    if not models:
        return {
            "success": False,
            "models": [],
            "source": "catalog",
            "message": "Bu provider için model listesi bulunamadı"
        }
    
    return {
        "success": True,
        "models": models,
        "source": "catalog",
        "message": f"{len(models)} model bulundu"
    }

@router.post("/{provider_id}/fetch-models")
async def fetch_models_live(
    provider_id: str,
    current_user = Depends(get_current_active_user)
):
    """Fetch available models from provider API (live discovery)"""
    db = get_db()
    
    provider = await db.ai_providers.find_one({"id": provider_id}, {"_id": 0})
    if not provider:
        raise HTTPException(status_code=404, detail="Provider bulunamadı")
    
    # Decrypt credentials
    try:
        encrypted_creds = provider.get("encrypted_credentials", {})
        credentials = encryption_service.decrypt_credentials(encrypted_creds)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Credential hatası: {str(e)}")
    
    # Fetch models
    result = await model_fetcher.fetch_models_from_provider(
        provider_family=provider["provider_family"],
        api_key=credentials.get("api_key"),
        api_base_url=provider.get("api_base_url")
    )
    
    # Store discovered models in provider record
    if result["success"] and result["source"] == "live":
        await db.ai_providers.update_one(
            {"id": provider_id},
            {
                "$set": {
                    "discovered_models": result["models"],
                    "models_fetched_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )
    
    return result

@router.post("", response_model=AIProviderResponse)
async def create_or_update_provider(
    provider_data: AIProviderCreate,
    current_user: dict = Depends(get_current_active_user)
):
    """Create or update AI provider"""
    db = get_db()
    
    # Check if provider exists
    existing = await db.ai_providers.find_one({
        "provider_name": provider_data.provider_name,
        "model_name": provider_data.model_name,
        "scope": provider_data.scope.value,
        "scope_id": provider_data.scope_id
    }, {"_id": 0})
    
    # Prepare credentials for encryption
    credentials_to_encrypt = {}
    if provider_data.api_key:
        credentials_to_encrypt["api_key"] = provider_data.api_key
    if provider_data.api_secret:
        credentials_to_encrypt["api_secret"] = provider_data.api_secret
    
    encrypted_credentials = encryption_service.encrypt_credentials(credentials_to_encrypt)
    
    if existing:
        # Update existing
        update_data = {
            "provider_family": provider_data.provider_family.value,
            "api_base_url": provider_data.api_base_url,
            "provider_settings": provider_data.provider_settings,
            "timeout_seconds": provider_data.timeout_seconds,
            "max_retries": provider_data.max_retries,
            "retry_delay_seconds": provider_data.retry_delay_seconds,
            "rate_limit_per_minute": provider_data.rate_limit_per_minute,
            "is_active": provider_data.is_active,
            "is_default": provider_data.is_default,
            "fallback_provider_id": provider_data.fallback_provider_id,
            "updated_at": datetime.now(timezone.utc)
        }
        
        if encrypted_credentials:
            existing_encrypted = existing.get("encrypted_credentials", {})
            existing_encrypted.update(encrypted_credentials)
            update_data["encrypted_credentials"] = existing_encrypted
        
        await db.ai_providers.update_one(
            {"id": existing["id"]},
            {"$set": update_data}
        )
        
        updated = await db.ai_providers.find_one({"id": existing["id"]}, {"_id": 0})
    else:
        # Create new
        new_provider = AIProvider(
            provider_type=provider_data.provider_type,
            provider_family=provider_data.provider_family,
            provider_name=provider_data.provider_name,
            model_name=provider_data.model_name,
            api_base_url=provider_data.api_base_url,
            provider_settings=provider_data.provider_settings,
            timeout_seconds=provider_data.timeout_seconds,
            max_retries=provider_data.max_retries,
            retry_delay_seconds=provider_data.retry_delay_seconds,
            rate_limit_per_minute=provider_data.rate_limit_per_minute,
            scope=provider_data.scope,
            scope_id=provider_data.scope_id,
            is_active=provider_data.is_active,
            is_default=provider_data.is_default,
            fallback_provider_id=provider_data.fallback_provider_id,
            encrypted_credentials=encrypted_credentials,
            created_by=current_user.id
        )
        
        await db.ai_providers.insert_one(new_provider.dict())
        updated = await db.ai_providers.find_one({"id": new_provider.id}, {"_id": 0})
    
    # Return masked response
    encrypted_creds = updated.get("encrypted_credentials", {})
    return AIProviderResponse(
        id=updated["id"],
        provider_type=updated["provider_type"],
        provider_family=updated["provider_family"],
        provider_name=updated["provider_name"],
        model_name=updated["model_name"],
        api_base_url=updated.get("api_base_url"),
        scope=updated["scope"],
        scope_id=updated.get("scope_id"),
        is_active=updated["is_active"],
        is_default=updated["is_default"],
        fallback_provider_id=updated.get("fallback_provider_id"),
        health_status=updated.get("health_status", "unknown"),
        test_status=updated.get("test_status"),
        last_tested_at=updated.get("last_tested_at"),
        last_used_at=updated.get("last_used_at"),
        total_requests=updated.get("total_requests", 0),
        failed_requests=updated.get("failed_requests", 0),
        discovered_models=updated.get("discovered_models", []),
        models_fetched_at=updated.get("models_fetched_at"),
        has_api_key="api_key" in encrypted_creds,
        has_api_secret="api_secret" in encrypted_creds,
        provider_settings=updated.get("provider_settings", {}),
        created_at=updated["created_at"],
        updated_at=updated["updated_at"]
    )

@router.post("/{provider_id}/test")
async def test_ai_provider(
    provider_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Test AI provider connection"""
    db = get_db()
    
    provider = await db.ai_providers.find_one({"id": provider_id}, {"_id": 0})
    if not provider:
        raise HTTPException(status_code=404, detail="Provider bulunamadı")
    
    # Decrypt credentials
    try:
        encrypted_creds = provider.get("encrypted_credentials", {})
        credentials = encryption_service.decrypt_credentials(encrypted_creds)
    except Exception as e:
        return {
            "success": False,
            "message": f"Credential şifre çözme hatası: {str(e)}"
        }
    
    # Test based on provider family
    test_result = await _test_ai_provider_connection(
        provider["provider_family"],
        provider.get("api_base_url"),
        credentials,
        provider["model_name"],
        provider["provider_type"]
    )
    
    # Update provider test status
    await db.ai_providers.update_one(
        {"id": provider_id},
        {"$set": {
            "test_status": "success" if test_result["success"] else "failed",
            "last_tested_at": datetime.now(timezone.utc),
            "health_status": "healthy" if test_result["success"] else "down"
        }}
    )
    
    return test_result

@router.patch("/{provider_id}/toggle")
async def toggle_ai_provider(
    provider_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Activate or deactivate AI provider"""
    db = get_db()
    
    provider = await db.ai_providers.find_one({"id": provider_id}, {"_id": 0})
    if not provider:
        raise HTTPException(status_code=404, detail="Provider bulunamadı")
    
    new_status = not provider["is_active"]
    
    await db.ai_providers.update_one(
        {"id": provider_id},
        {"$set": {
            "is_active": new_status,
            "updated_at": datetime.now(timezone.utc)
        }}
    )
    
    return {
        "success": True,
        "is_active": new_status,
        "message": f"Provider {'aktif' if new_status else 'pasif'} edildi"
    }

@router.patch("/{provider_id}/set-default")
async def set_default_provider(
    provider_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Set provider as default for its type"""
    db = get_db()
    
    provider = await db.ai_providers.find_one({"id": provider_id}, {"_id": 0})
    if not provider:
        raise HTTPException(status_code=404, detail="Provider bulunamadı")
    
    # Unset other defaults of the same type and scope
    await db.ai_providers.update_many(
        {
            "provider_type": provider["provider_type"],
            "scope": provider["scope"],
            "scope_id": provider.get("scope_id"),
            "id": {"$ne": provider_id}
        },
        {"$set": {"is_default": False}}
    )
    
    # Set this as default
    await db.ai_providers.update_one(
        {"id": provider_id},
        {"$set": {"is_default": True, "updated_at": datetime.now(timezone.utc)}}
    )
    
    return {
        "success": True,
        "message": "Default provider ayarlandı"
    }

@router.delete("/{provider_id}")
async def delete_ai_provider(
    provider_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Delete AI provider"""
    db = get_db()
    
    result = await db.ai_providers.delete_one({"id": provider_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Provider bulunamadı")
    
    return {
        "success": True,
        "message": "AI provider silindi"
    }

# ============== TASK MAPPING ENDPOINTS ==============

@router.get("/mappings")
async def list_task_mappings(
    task_type: Optional[str] = None,
    current_user: dict = Depends(get_current_active_user)
):
    """List AI provider task mappings"""
    db = get_db()
    
    query = {}
    if task_type:
        query["task_type"] = task_type
    
    mappings = await db.ai_provider_mappings.find(query, {"_id": 0}).to_list(1000)
    return mappings

@router.post("/mappings")
async def create_task_mapping(
    mapping_data: dict,
    current_user: dict = Depends(get_current_active_user)
):
    """Create or update task-to-provider mapping"""
    db = get_db()
    
    task_type = mapping_data.get("task_type")
    scope = mapping_data.get("scope", "system")
    scope_id = mapping_data.get("scope_id")
    
    # Check if mapping exists
    existing = await db.ai_provider_mappings.find_one({
        "task_type": task_type,
        "scope": scope,
        "scope_id": scope_id
    }, {"_id": 0})
    
    if existing:
        # Update
        await db.ai_provider_mappings.update_one(
            {"id": existing["id"]},
            {"$set": {
                "primary_provider_id": mapping_data["primary_provider_id"],
                "fallback_provider_ids": mapping_data.get("fallback_provider_ids", []),
                "is_active": mapping_data.get("is_active", True),
                "updated_at": datetime.now(timezone.utc)
            }}
        )
        return await db.ai_provider_mappings.find_one({"id": existing["id"]}, {"_id": 0})
    else:
        # Create new
        new_mapping = AIProviderMapping(
            task_type=task_type,
            primary_provider_id=mapping_data["primary_provider_id"],
            fallback_provider_ids=mapping_data.get("fallback_provider_ids", []),
            scope=scope,
            scope_id=scope_id,
            is_active=mapping_data.get("is_active", True)
        )
        await db.ai_provider_mappings.insert_one(new_mapping.dict())
        return new_mapping.dict()

@router.delete("/mappings/{mapping_id}")
async def delete_task_mapping(
    mapping_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Delete task mapping"""
    db = get_db()
    
    result = await db.ai_provider_mappings.delete_one({"id": mapping_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Mapping bulunamadı")
    
    return {
        "success": True,
        "message": "Task mapping silindi"
    }

# ============== TEST HELPERS ==============

async def _test_ai_provider_connection(
    provider_family: str,
    api_base_url: Optional[str],
    credentials: dict,
    model_name: str,
    provider_type: str
) -> dict:
    """Test AI provider connection"""
    
    api_key = credentials.get("api_key")
    
    if not api_key:
        return {"success": False, "message": "API key bulunamadı"}
    
    try:
        if provider_family == "openai":
            return await _test_openai(api_base_url or "https://api.openai.com/v1", api_key, model_name, provider_type)
        elif provider_family == "google":
            return await _test_google(api_key, model_name, provider_type)
        elif provider_family == "anthropic":
            return await _test_anthropic(api_key, model_name)
        elif provider_family in ["ollama", "vllm", "custom"]:
            return await _test_openai_compatible(api_base_url, api_key, model_name, provider_type)
        else:
            return {
                "success": False,
                "message": f"Provider family {provider_family} test desteği henüz eklenmedi"
            }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Test hatası: {str(e)}"
        }

async def _test_openai(base_url: str, api_key: str, model: str, provider_type: str) -> dict:
    """Test OpenAI or OpenAI-compatible endpoint"""
    try:
        if provider_type == "image":
            # Test image generation
            url = f"{base_url}/images/generations"
            headers = {"Authorization": f"Bearer {api_key}"}
            payload = {"model": model, "prompt": "test", "n": 1, "size": "1024x1024"}
        else:
            # Test chat completion
            url = f"{base_url}/chat/completions"
            headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
            payload = {"model": model, "messages": [{"role": "user", "content": "test"}], "max_tokens": 5}
        
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                return {"success": True, "message": f"✅ {model} bağlantısı başarılı"}
            else:
                return {"success": False, "message": f"API hatası: {response.status_code} - {response.text[:200]}"}
    
    except Exception as e:
        return {"success": False, "message": f"Bağlantı hatası: {str(e)}"}

async def _test_google(api_key: str, model: str, provider_type: str) -> dict:
    """Test Google AI (Gemini) connection"""
    try:
        if provider_type == "image":
            # Nano Banana test
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateImage"
        else:
            # Gemini text test
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        
        headers = {"Content-Type": "application/json"}
        params = {"key": api_key}
        
        if provider_type == "image":
            payload = {"prompt": {"text": "test image"}}
        else:
            payload = {"contents": [{"parts": [{"text": "test"}]}]}
        
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(url, json=payload, headers=headers, params=params)
            
            if response.status_code == 200:
                return {"success": True, "message": f"✅ {model} bağlantısı başarılı"}
            else:
                return {"success": False, "message": f"Google AI hatası: {response.status_code} - {response.text[:200]}"}
    
    except Exception as e:
        return {"success": False, "message": f"Bağlantı hatası: {str(e)}"}

async def _test_anthropic(api_key: str, model: str) -> dict:
    """Test Anthropic (Claude) connection"""
    try:
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": "test"}],
            "max_tokens": 5
        }
        
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                return {"success": True, "message": f"✅ {model} bağlantısı başarılı"}
            else:
                return {"success": False, "message": f"Anthropic hatası: {response.status_code} - {response.text[:200]}"}
    
    except Exception as e:
        return {"success": False, "message": f"Bağlantı hatası: {str(e)}"}

async def _test_openai_compatible(base_url: str, api_key: str, model: str, provider_type: str) -> dict:
    """Test OpenAI-compatible endpoint (Ollama, vLLM, custom)"""
    if not base_url:
        return {"success": False, "message": "API base URL gerekli"}
    
    try:
        url = f"{base_url}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        
        payload = {"model": model, "messages": [{"role": "user", "content": "test"}], "max_tokens": 5}
        
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                return {"success": True, "message": f"✅ {model} bağlantısı başarılı"}
            else:
                return {"success": False, "message": f"API hatası: {response.status_code} - {response.text[:200]}"}
    
    except Exception as e:
        return {"success": False, "message": f"Bağlantı hatası: {str(e)}"}
