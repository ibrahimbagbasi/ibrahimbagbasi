"""AI Provider resolver for task-based model selection with fallback"""
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from database import get_db
from models import AIProviderType, AITaskType, IntegrationScope
from services.encryption_service import encryption_service

class AIProviderResolver:
    """Resolve AI providers for specific tasks with fallback logic"""
    
    async def resolve_provider_for_task(
        self,
        task_type: AITaskType,
        workspace_id: Optional[str] = None,
        brand_id: Optional[str] = None,
        account_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Resolve AI provider for a specific task
        Priority: explicit mapping > default provider > any active provider
        """
        db = get_db()
        
        # Try to find explicit task mapping with scope priority
        mapping = await self._find_task_mapping(
            task_type, account_id, brand_id, workspace_id
        )
        
        if mapping:
            provider = await self._get_provider_by_id(mapping["primary_provider_id"])
            if provider and provider.get("is_active"):
                return self._decrypt_and_return(provider)
            
            # Try fallback providers
            for fallback_id in mapping.get("fallback_provider_ids", []):
                provider = await self._get_provider_by_id(fallback_id)
                if provider and provider.get("is_active"):
                    await self._log_fallback(mapping["primary_provider_id"], fallback_id, task_type, "primary_inactive")
                    return self._decrypt_and_return(provider)
        
        # No explicit mapping found, try default provider for this task's type
        provider_type = self._task_to_provider_type(task_type)
        default_provider = await self._find_default_provider(provider_type, workspace_id, brand_id)
        
        if default_provider:
            return self._decrypt_and_return(default_provider)
        
        # Last resort: any active provider of the correct type
        any_provider = await db.ai_providers.find_one({
            "provider_type": provider_type.value,
            "is_active": True
        }, {"_id": 0})
        
        if any_provider:
            return self._decrypt_and_return(any_provider)
        
        return None
    
    async def _find_task_mapping(
        self,
        task_type: AITaskType,
        account_id: Optional[str],
        brand_id: Optional[str],
        workspace_id: Optional[str]
    ) -> Optional[Dict[str, Any]]:
        """Find task mapping with scope priority"""
        db = get_db()
        
        # Account scope
        if account_id:
            mapping = await db.ai_provider_mappings.find_one({
                "task_type": task_type.value,
                "scope": IntegrationScope.ACCOUNT.value,
                "scope_id": account_id,
                "is_active": True
            }, {"_id": 0})
            if mapping:
                return mapping
        
        # Brand scope
        if brand_id:
            mapping = await db.ai_provider_mappings.find_one({
                "task_type": task_type.value,
                "scope": IntegrationScope.BRAND.value,
                "scope_id": brand_id,
                "is_active": True
            }, {"_id": 0})
            if mapping:
                return mapping
        
        # Workspace scope
        if workspace_id:
            mapping = await db.ai_provider_mappings.find_one({
                "task_type": task_type.value,
                "scope": IntegrationScope.WORKSPACE.value,
                "scope_id": workspace_id,
                "is_active": True
            }, {"_id": 0})
            if mapping:
                return mapping
        
        # System scope
        mapping = await db.ai_provider_mappings.find_one({
            "task_type": task_type.value,
            "scope": IntegrationScope.SYSTEM.value,
            "is_active": True
        }, {"_id": 0})
        
        return mapping
    
    async def _find_default_provider(
        self,
        provider_type: AIProviderType,
        workspace_id: Optional[str],
        brand_id: Optional[str]
    ) -> Optional[Dict[str, Any]]:
        """Find default provider with scope priority"""
        db = get_db()
        
        # Brand default
        if brand_id:
            provider = await db.ai_providers.find_one({
                "provider_type": provider_type.value,
                "scope": IntegrationScope.BRAND.value,
                "scope_id": brand_id,
                "is_default": True,
                "is_active": True
            }, {"_id": 0})
            if provider:
                return provider
        
        # Workspace default
        if workspace_id:
            provider = await db.ai_providers.find_one({
                "provider_type": provider_type.value,
                "scope": IntegrationScope.WORKSPACE.value,
                "scope_id": workspace_id,
                "is_default": True,
                "is_active": True
            }, {"_id": 0})
            if provider:
                return provider
        
        # System default
        provider = await db.ai_providers.find_one({
            "provider_type": provider_type.value,
            "scope": IntegrationScope.SYSTEM.value,
            "is_default": True,
            "is_active": True
        }, {"_id": 0})
        
        return provider
    
    async def _get_provider_by_id(self, provider_id: str) -> Optional[Dict[str, Any]]:
        """Get provider by ID"""
        db = get_db()
        return await db.ai_providers.find_one({"id": provider_id}, {"_id": 0})
    
    def _decrypt_and_return(self, provider: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Decrypt credentials and return provider config"""
        try:
            encrypted_creds = provider.get("encrypted_credentials", {})
            decrypted_creds = encryption_service.decrypt_credentials(encrypted_creds)
            
            result = {**provider}
            result["credentials"] = decrypted_creds
            result.pop("encrypted_credentials", None)
            
            return result
        except Exception as e:
            print(f"❌ Provider decryption failed: {e}")
            return None
    
    def _task_to_provider_type(self, task_type: AITaskType) -> AIProviderType:
        """Map task type to provider type"""
        task_mapping = {
            # Research tasks
            AITaskType.NEWS_RESEARCH: AIProviderType.RESEARCH,
            AITaskType.SUMMARIZATION: AIProviderType.RESEARCH,
            AITaskType.REWRITING: AIProviderType.RESEARCH,
            AITaskType.VERIFICATION: AIProviderType.RESEARCH,
            AITaskType.SIGNAL_ANALYSIS: AIProviderType.RESEARCH,
            # Writing tasks
            AITaskType.X_POST_GENERATION: AIProviderType.WRITING,
            AITaskType.X_THREAD_GENERATION: AIProviderType.WRITING,
            AITaskType.INSTAGRAM_CAPTION: AIProviderType.WRITING,
            AITaskType.TIKTOK_SCRIPT: AIProviderType.WRITING,
            AITaskType.FACEBOOK_POST: AIProviderType.WRITING,
            AITaskType.FACEBOOK_CAPTION: AIProviderType.WRITING,
            AITaskType.TITLE_GENERATION: AIProviderType.WRITING,
            AITaskType.HASHTAG_GENERATION: AIProviderType.WRITING,
            # Image tasks
            AITaskType.NEWS_IMAGE: AIProviderType.IMAGE,
            AITaskType.THUMBNAIL: AIProviderType.IMAGE,
            AITaskType.SOCIAL_MEDIA_IMAGE: AIProviderType.IMAGE,
            # Audio tasks
            AITaskType.VOICEOVER: AIProviderType.AUDIO,
            AITaskType.TTS: AIProviderType.AUDIO,
        }
        return task_mapping.get(task_type, AIProviderType.WRITING)
    
    async def _log_fallback(
        self,
        failed_provider_id: str,
        fallback_provider_id: str,
        task_type: AITaskType,
        reason: str
    ):
        """Log fallback event"""
        db = get_db()
        log = {
            "provider_id": fallback_provider_id,
            "task_type": task_type.value,
            "request_type": "fallback",
            "status": "triggered",
            "fallback_triggered": True,
            "fallback_reason": f"Primary provider {failed_provider_id} {reason}",
            "created_at": datetime.now(timezone.utc)
        }
        await db.provider_usage_logs.insert_one(log)
    
    async def log_provider_usage(
        self,
        provider_id: str,
        task_type: AITaskType,
        status: str,
        error_message: Optional[str] = None,
        response_time_ms: Optional[float] = None,
        tokens_used: Optional[int] = None,
        workspace_id: Optional[str] = None
    ):
        """Log provider usage for analytics and health tracking"""
        db = get_db()
        log = {
            "provider_id": provider_id,
            "task_type": task_type.value,
            "request_type": "primary",
            "status": status,
            "error_message": error_message,
            "response_time_ms": response_time_ms,
            "tokens_used": tokens_used,
            "workspace_id": workspace_id,
            "fallback_triggered": False,
            "created_at": datetime.now(timezone.utc)
        }
        await db.provider_usage_logs.insert_one(log)
        
        # Update provider stats
        if status == "success":
            await db.ai_providers.update_one(
                {"id": provider_id},
                {
                    "$inc": {"total_requests": 1},
                    "$set": {
                        "last_used_at": datetime.now(timezone.utc),
                        "health_status": "healthy"
                    }
                }
            )
        else:
            await db.ai_providers.update_one(
                {"id": provider_id},
                {
                    "$inc": {"total_requests": 1, "failed_requests": 1},
                    "$set": {
                        "health_status": "degraded" if status == "failed" else "down"
                    }
                }
            )


    async def get_llm_client_for_task(
        self,
        task_type: AITaskType,
        workspace_id: Optional[str] = None,
        brand_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Get configured LLM client for a specific task"""
        provider_config = await self.resolve_provider_for_task(
            task_type, workspace_id, brand_id
        )
        
        if not provider_config:
            return None
        
        # Return provider config with decrypted credentials
        # Actual client creation should be done by the calling service
        return {
            "provider_id": provider_config["id"],
            "provider_family": provider_config["provider_family"],
            "model_name": provider_config["model_name"],
            "api_key": provider_config["credentials"].get("api_key"),
            "api_base_url": provider_config.get("api_base_url"),
            "provider_settings": provider_config.get("provider_settings", {})
        }

# Global instance
ai_provider_resolver = AIProviderResolver()
