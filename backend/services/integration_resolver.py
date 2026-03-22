"""Integration resolver for scope-based credential resolution"""
from typing import Optional, Dict, Any
from database import get_db
from models import Platform, IntegrationScope, PlatformIntegration
from services.encryption_service import encryption_service

class IntegrationResolver:
    """Resolve active platform integration based on scope hierarchy"""
    
    async def resolve_integration(
        self,
        platform: Platform,
        account_id: Optional[str] = None,
        brand_id: Optional[str] = None,
        workspace_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Resolve platform integration with scope priority:
        account > brand > workspace > system
        
        Returns decrypted credentials if found and active
        """
        db = get_db()
        
        # Try account scope first
        if account_id:
            integration = await db.platform_integrations.find_one({
                "platform_type": platform.value,
                "scope": IntegrationScope.ACCOUNT.value,
                "scope_id": account_id,
                "is_active": True,
                "is_configured": True
            }, {"_id": 0})
            
            if integration:
                return self._decrypt_and_return(integration)
        
        # Try brand scope
        if brand_id:
            integration = await db.platform_integrations.find_one({
                "platform_type": platform.value,
                "scope": IntegrationScope.BRAND.value,
                "scope_id": brand_id,
                "is_active": True,
                "is_configured": True
            }, {"_id": 0})
            
            if integration:
                return self._decrypt_and_return(integration)
        
        # Try workspace scope
        if workspace_id:
            integration = await db.platform_integrations.find_one({
                "platform_type": platform.value,
                "scope": IntegrationScope.WORKSPACE.value,
                "scope_id": workspace_id,
                "is_active": True,
                "is_configured": True
            }, {"_id": 0})
            
            if integration:
                return self._decrypt_and_return(integration)
        
        # Try system scope
        integration = await db.platform_integrations.find_one({
            "platform_type": platform.value,
            "scope": IntegrationScope.SYSTEM.value,
            "is_active": True,
            "is_configured": True
        }, {"_id": 0})
        
        if integration:
            return self._decrypt_and_return(integration)
        
        return None
    
    def _decrypt_and_return(self, integration: Dict[str, Any]) -> Dict[str, Any]:
        """Decrypt credentials and return full integration config"""
        try:
            encrypted_creds = integration.get("encrypted_credentials", {})
            decrypted_creds = encryption_service.decrypt_credentials(encrypted_creds)
            
            # Merge decrypted credentials back into integration
            result = {**integration}
            result["credentials"] = decrypted_creds
            
            # Remove encrypted_credentials from response
            result.pop("encrypted_credentials", None)
            
            return result
        except Exception as e:
            print(f"❌ Decryption failed for integration {integration.get('id')}: {e}")
            return None
    
    async def get_all_integrations(
        self,
        platform: Optional[Platform] = None,
        scope: Optional[IntegrationScope] = None,
        scope_id: Optional[str] = None,
        include_inactive: bool = False
    ) -> list:
        """Get all integrations with optional filters"""
        db = get_db()
        
        query = {}
        if platform:
            query["platform_type"] = platform.value
        if scope:
            query["scope"] = scope.value
        if scope_id:
            query["scope_id"] = scope_id
        if not include_inactive:
            query["is_active"] = True
        
        integrations = await db.platform_integrations.find(query, {"_id": 0}).to_list(1000)
        return integrations

# Global instance
integration_resolver = IntegrationResolver()
