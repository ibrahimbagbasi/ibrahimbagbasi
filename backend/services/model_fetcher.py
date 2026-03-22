"""Model fetcher service for live model discovery"""
import httpx
from typing import Dict, List, Optional
from services.model_catalog import PROVIDER_CATALOG, ModelCapability

class ModelFetcherService:
    """Fetch available models from AI providers"""
    
    async def fetch_models_from_provider(
        self,
        provider_family: str,
        api_key: Optional[str],
        api_base_url: Optional[str] = None
    ) -> Dict:
        """
        Fetch available models from provider API
        
        Returns:
            {
                "success": bool,
                "models": [{"model_id": str, "display_name": str, ...}],
                "source": "live" | "cached" | "catalog",
                "message": str
            }
        """
        
        provider_info = PROVIDER_CATALOG.get(provider_family)
        
        if not provider_info:
            return {
                "success": False,
                "models": [],
                "source": "catalog",
                "message": f"Provider {provider_family} desteklenmiyor"
            }
        
        # Check if provider supports model fetching
        if not provider_info.get("supports_model_fetch"):
            # Return curated catalog models
            models = [model.to_dict() for model in provider_info.get("models", [])]
            return {
                "success": True,
                "models": models,
                "source": "catalog",
                "message": f"{provider_info['display_name']} için curated model listesi kullanılıyor"
            }
        
        # Attempt live fetch
        try:
            if provider_family == "openai":
                return await self._fetch_openai_models(api_key, api_base_url)
            elif provider_family == "google":
                return await self._fetch_gemini_models(api_key)
            elif provider_family == "ollama":
                return await self._fetch_ollama_models(api_base_url or "http://localhost:11434")
            elif provider_family == "vllm":
                return await self._fetch_vllm_models(api_base_url)
            elif provider_family == "elevenlabs":
                return await self._fetch_elevenlabs_models(api_key)
            elif provider_family == "custom":
                return await self._fetch_openai_compatible_models(api_base_url, api_key)
            else:
                # Fallback to catalog
                models = [model.to_dict() for model in provider_info.get("models", [])]
                return {
                    "success": True,
                    "models": models,
                    "source": "catalog",
                    "message": "Curated model listesi kullanılıyor"
                }
        
        except Exception as e:
            # On error, return catalog fallback
            models = [model.to_dict() for model in provider_info.get("models", [])]
            return {
                "success": False,
                "models": models,
                "source": "catalog",
                "message": f"Live fetch başarısız: {str(e)}. Catalog kullanılıyor."
            }
    
    async def _fetch_openai_models(self, api_key: str, base_url: Optional[str]) -> Dict:
        """Fetch OpenAI models"""
        url = f"{base_url or 'https://api.openai.com/v1'}/models"
        headers = {"Authorization": f"Bearer {api_key}"}
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                models = []
                
                for model_obj in data.get("data", []):
                    model_id = model_obj.get("id")
                    # Filter relevant models (skip fine-tunes, old models)
                    if any(prefix in model_id for prefix in ["gpt-", "dall-e", "tts-", "whisper", "o1", "o3"]):
                        models.append({
                            "model_id": model_id,
                            "display_name": model_id,
                            "capabilities": self._infer_capabilities_from_name(model_id),
                            "owned_by": model_obj.get("owned_by")
                        })
                
                return {
                    "success": True,
                    "models": models,
                    "source": "live",
                    "message": f"{len(models)} model bulundu"
                }
            else:
                raise Exception(f"API Error: {response.status_code}")
    
    async def _fetch_gemini_models(self, api_key: str) -> Dict:
        """Fetch Gemini models"""
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url)
            
            if response.status_code == 200:
                data = response.json()
                models = []
                
                for model_obj in data.get("models", []):
                    name = model_obj.get("name", "").replace("models/", "")
                    display_name = model_obj.get("displayName", name)
                    
                    # Filter relevant models
                    if any(keyword in name for keyword in ["gemini", "imagen", "nano"]):
                        models.append({
                            "model_id": name,
                            "display_name": display_name,
                            "capabilities": self._infer_capabilities_from_name(name)
                        })
                
                return {
                    "success": True,
                    "models": models,
                    "source": "live",
                    "message": f"{len(models)} Gemini model bulundu"
                }
            else:
                raise Exception(f"API Error: {response.status_code}")
    
    async def _fetch_ollama_models(self, base_url: str) -> Dict:
        """Fetch Ollama models"""
        url = f"{base_url}/api/tags"
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url)
            
            if response.status_code == 200:
                data = response.json()
                models = []
                
                for model_obj in data.get("models", []):
                    model_name = model_obj.get("name")
                    models.append({
                        "model_id": model_name,
                        "display_name": model_name,
                        "capabilities": [ModelCapability.TEXT_GENERATION.value, ModelCapability.REASONING.value],
                        "size": model_obj.get("size"),
                        "modified_at": model_obj.get("modified_at")
                    })
                
                return {
                    "success": True,
                    "models": models,
                    "source": "live",
                    "message": f"{len(models)} Ollama model bulundu"
                }
            else:
                raise Exception(f"Ollama API Error: {response.status_code}")
    
    async def _fetch_vllm_models(self, base_url: str) -> Dict:
        """Fetch vLLM models (OpenAI-compatible)"""
        url = f"{base_url}/v1/models"
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url)
            
            if response.status_code == 200:
                data = response.json()
                models = []
                
                for model_obj in data.get("data", []):
                    model_id = model_obj.get("id")
                    models.append({
                        "model_id": model_id,
                        "display_name": model_id,
                        "capabilities": [ModelCapability.TEXT_GENERATION.value, ModelCapability.REASONING.value]
                    })
                
                return {
                    "success": True,
                    "models": models,
                    "source": "live",
                    "message": f"{len(models)} vLLM model bulundu"
                }
            else:
                raise Exception(f"vLLM API Error: {response.status_code}")
    
    async def _fetch_elevenlabs_models(self, api_key: str) -> Dict:
        """Fetch ElevenLabs models"""
        url = "https://api.elevenlabs.io/v1/models"
        headers = {"xi-api-key": api_key}
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                models = []
                
                for model_obj in data:
                    model_id = model_obj.get("model_id")
                    name = model_obj.get("name")
                    models.append({
                        "model_id": model_id,
                        "display_name": name,
                        "capabilities": [ModelCapability.AUDIO_GENERATION.value]
                    })
                
                return {
                    "success": True,
                    "models": models,
                    "source": "live",
                    "message": f"{len(models)} ElevenLabs model bulundu"
                }
            else:
                raise Exception(f"ElevenLabs API Error: {response.status_code}")
    
    async def _fetch_openai_compatible_models(self, base_url: str, api_key: Optional[str]) -> Dict:
        """Fetch models from OpenAI-compatible endpoint"""
        url = f"{base_url}/v1/models"
        headers = {}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                models = []
                
                for model_obj in data.get("data", []):
                    model_id = model_obj.get("id")
                    models.append({
                        "model_id": model_id,
                        "display_name": model_id,
                        "capabilities": self._infer_capabilities_from_name(model_id)
                    })
                
                return {
                    "success": True,
                    "models": models,
                    "source": "live",
                    "message": f"{len(models)} model bulundu"
                }
            else:
                raise Exception(f"API Error: {response.status_code}")
    
    def _infer_capabilities_from_name(self, model_name: str) -> List[str]:
        """Infer model capabilities from name"""
        caps = []
        name_lower = model_name.lower()
        
        # Text generation
        if any(kw in name_lower for kw in ["gpt", "claude", "gemini", "llama", "mistral", "qwen", "chat", "text"]):
            caps.append(ModelCapability.TEXT_GENERATION.value)
        
        # Reasoning
        if any(kw in name_lower for kw in ["o1", "o3", "opus", "reasoning", "deepseek"]):
            caps.append(ModelCapability.REASONING.value)
        
        # Code
        if any(kw in name_lower for kw in ["code", "coder"]):
            caps.append(ModelCapability.CODE_GENERATION.value)
        
        # Image generation
        if any(kw in name_lower for kw in ["dall-e", "imagen", "banana", "flux", "sdxl", "stable-diffusion", "image"]):
            caps.append(ModelCapability.IMAGE_GENERATION.value)
        
        # Audio
        if any(kw in name_lower for kw in ["tts", "whisper", "eleven", "audio", "voice"]):
            caps.append(ModelCapability.AUDIO_GENERATION.value)
        
        # Vision
        if any(kw in name_lower for kw in ["vision", "4o", "pro"]) and "gpt" in name_lower:
            caps.append(ModelCapability.IMAGE_UNDERSTANDING.value)
        
        return caps if caps else [ModelCapability.TEXT_GENERATION.value]

# Global instance
model_fetcher = ModelFetcherService()
