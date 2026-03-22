"""Platform publishing abstraction layer for multi-platform support"""
from typing import Dict, Any, Optional
from models import Platform
from services.integration_resolver import integration_resolver
import httpx
from datetime import datetime, timezone

class PlatformPublisher:
    """Unified publishing interface for all social media platforms"""
    
    async def publish(
        self,
        platform: Platform,
        content: Dict[str, Any],
        account_id: str,
        brand_id: str,
        workspace_id: str,
        mock_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Publish content to specified platform
        
        Args:
            platform: Target platform
            content: Post content (text, media_urls, etc.)
            account_id: Connected account ID
            brand_id: Brand ID
            workspace_id: Workspace ID
            mock_mode: If True, simulate publishing without real API call
        
        Returns:
            {
                "success": bool,
                "platform_post_id": str,
                "platform_post_url": str,
                "message": str,
                "error": str (if failed)
            }
        """
        
        if mock_mode:
            return self._mock_publish(platform, content)
        
        # Resolve integration credentials
        integration = await integration_resolver.resolve_integration(
            platform=platform,
            account_id=account_id,
            brand_id=brand_id,
            workspace_id=workspace_id
        )
        
        if not integration:
            return {
                "success": False,
                "error": f"{platform.value} entegrasyonu yapılandırılmamış. Lütfen Admin panelinden platform bağlantısını kurun."
            }
        
        # Route to platform-specific publisher
        if platform == Platform.X:
            return await self._publish_to_x(content, integration)
        elif platform == Platform.INSTAGRAM:
            return await self._publish_to_instagram(content, integration)
        elif platform == Platform.TIKTOK:
            return await self._publish_to_tiktok(content, integration)
        elif platform == Platform.FACEBOOK:
            return await self._publish_to_facebook(content, integration)
        else:
            return {
                "success": False,
                "error": f"Platform {platform.value} henüz desteklenmiyor"
            }
    
    def _mock_publish(self, platform: Platform, content: Dict[str, Any]) -> Dict[str, Any]:
        """Mock publishing for testing without real credentials"""
        mock_id = f"mock_{platform.value}_{datetime.now(timezone.utc).timestamp()}"
        return {
            "success": True,
            "platform_post_id": mock_id,
            "platform_post_url": f"https://{platform.value}.com/mock/{mock_id}",
            "message": f"[MOCK MODE] {platform.value} platformunda yayınlandı (simülasyon)",
            "mock": True
        }
    
    async def _publish_to_x(self, content: Dict[str, Any], integration: Dict[str, Any]) -> Dict[str, Any]:
        """Publish to X (Twitter)"""
        try:
            credentials = integration.get("credentials", {})
            oauth_version = integration.get("oauth_version")
            
            if oauth_version == "2.0":
                # OAuth 2.0 - use bearer token
                bearer_token = credentials.get("bearer_token") or credentials.get("access_token")
                if not bearer_token:
                    return {"success": False, "error": "Bearer token bulunamadı"}
                
                # Twitter API v2 endpoint
                url = "https://api.twitter.com/2/tweets"
                headers = {
                    "Authorization": f"Bearer {bearer_token}",
                    "Content-Type": "application/json"
                }
                payload = {"text": content.get("main_text", "")}
                
                async with httpx.AsyncClient(timeout=30) as client:
                    response = await client.post(url, json=payload, headers=headers)
                    
                    if response.status_code in [200, 201]:
                        data = response.json()
                        tweet_id = data.get("data", {}).get("id")
                        return {
                            "success": True,
                            "platform_post_id": tweet_id,
                            "platform_post_url": f"https://twitter.com/i/web/status/{tweet_id}",
                            "message": "Tweet başarıyla yayınlandı"
                        }
                    else:
                        return {
                            "success": False,
                            "error": f"Twitter API hatası: {response.status_code} - {response.text}"
                        }
            
            else:
                # OAuth 1.0a - requires tweepy or similar library
                return {
                    "success": False,
                    "error": "OAuth 1.0a için tweepy kütüphanesi gerekiyor. Lütfen OAuth 2.0 kullanın veya tweepy kurulumunu yapın."
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"X yayınlama hatası: {str(e)}"
            }
    
    async def _publish_to_instagram(self, content: Dict[str, Any], integration: Dict[str, Any]) -> Dict[str, Any]:
        """Publish to Instagram (Meta Graph API)"""
        try:
            credentials = integration.get("credentials", {})
            access_token = credentials.get("access_token")
            
            if not access_token:
                return {"success": False, "error": "Instagram access token bulunamadı"}
            
            # Instagram Graph API requires page_id and media upload
            # For now, return framework-ready response
            return {
                "success": False,
                "error": "Instagram Graph API implementasyonu devam ediyor. Media upload ve container creation gerekiyor."
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Instagram yayınlama hatası: {str(e)}"
            }
    
    async def _publish_to_tiktok(self, content: Dict[str, Any], integration: Dict[str, Any]) -> Dict[str, Any]:
        """Publish to TikTok"""
        try:
            credentials = integration.get("credentials", {})
            access_token = credentials.get("access_token")
            
            if not access_token:
                return {"success": False, "error": "TikTok access token bulunamadı"}
            
            # TikTok API implementation
            return {
                "success": False,
                "error": "TikTok API implementasyonu devam ediyor. Video upload pipeline gerekiyor."
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"TikTok yayınlama hatası: {str(e)}"
            }
    
    async def _publish_to_facebook(self, content: Dict[str, Any], integration: Dict[str, Any]) -> Dict[str, Any]:
        """Publish to Facebook"""
        try:
            credentials = integration.get("credentials", {})
            access_token = credentials.get("access_token")
            page_id = integration.get("custom_settings", {}).get("page_id")
            
            if not access_token:
                return {"success": False, "error": "Facebook access token bulunamadı"}
            
            if not page_id:
                return {"success": False, "error": "Facebook page ID yapılandırılmamış"}
            
            # Facebook Graph API
            url = f"https://graph.facebook.com/v18.0/{page_id}/feed"
            params = {
                "message": content.get("main_text", ""),
                "access_token": access_token
            }
            
            # Add media if present
            if content.get("media_urls"):
                params["link"] = content["media_urls"][0]
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(url, data=params)
                
                if response.status_code == 200:
                    data = response.json()
                    post_id = data.get("id")
                    return {
                        "success": True,
                        "platform_post_id": post_id,
                        "platform_post_url": f"https://facebook.com/{post_id}",
                        "message": "Facebook'ta başarıyla yayınlandı"
                    }
                else:
                    return {
                        "success": False,
                        "error": f"Facebook API hatası: {response.status_code} - {response.text}"
                    }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Facebook yayınlama hatası: {str(e)}"
            }
    
    def _task_to_provider_type(self, task_type) -> str:
        """Map task type to provider type"""
        # This is used internally, mapping already exists in ai_provider_resolver
        pass
    
    async def _log_fallback(self, failed_id: str, fallback_id: str, task_type, reason: str):
        """Log fallback event"""
        # Delegated to ai_provider_resolver
        pass

# Global instance
platform_publisher = PlatformPublisher()
