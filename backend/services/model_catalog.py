"""AI Provider Model Catalog - Curated provider and model metadata"""
from typing import Dict, List, Optional
from enum import Enum

class ModelCapability(str, Enum):
    """Model capability types"""
    TEXT_GENERATION = "text_generation"
    REASONING = "reasoning"
    CODE_GENERATION = "code_generation"
    IMAGE_GENERATION = "image_generation"
    IMAGE_UNDERSTANDING = "image_understanding"
    AUDIO_GENERATION = "audio_generation"
    AUDIO_TRANSCRIPTION = "audio_transcription"
    VIDEO_GENERATION = "video_generation"
    EMBEDDINGS = "embeddings"

class ProviderModelInfo:
    """Single model metadata"""
    def __init__(
        self,
        model_id: str,
        display_name: str,
        capabilities: List[ModelCapability],
        context_limit: Optional[int] = None,
        supports_streaming: bool = False,
        cost_tier: str = "standard",  # free, low, standard, high, premium
        deprecated: bool = False,
        release_date: Optional[str] = None
    ):
        self.model_id = model_id
        self.display_name = display_name
        self.capabilities = capabilities
        self.context_limit = context_limit
        self.supports_streaming = supports_streaming
        self.cost_tier = cost_tier
        self.deprecated = deprecated
        self.release_date = release_date
    
    def to_dict(self):
        return {
            "model_id": self.model_id,
            "display_name": self.display_name,
            "capabilities": [c.value for c in self.capabilities],
            "context_limit": self.context_limit,
            "supports_streaming": self.supports_streaming,
            "cost_tier": self.cost_tier,
            "deprecated": self.deprecated,
            "release_date": self.release_date
        }

# ============== OPENAI MODELS ==============

OPENAI_MODELS = [
    # Text models
    ProviderModelInfo("gpt-4o", "GPT-4o", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING, ModelCapability.IMAGE_UNDERSTANDING], 128000, True, "high", False, "2024-08"),
    ProviderModelInfo("gpt-4o-mini", "GPT-4o Mini", [ModelCapability.TEXT_GENERATION, ModelCapability.IMAGE_UNDERSTANDING], 128000, True, "low", False, "2024-07"),
    ProviderModelInfo("gpt-4-turbo", "GPT-4 Turbo", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING, ModelCapability.IMAGE_UNDERSTANDING], 128000, True, "high", False, "2024-04"),
    ProviderModelInfo("gpt-4", "GPT-4", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 8192, True, "high", False, "2023-06"),
    ProviderModelInfo("gpt-3.5-turbo", "GPT-3.5 Turbo", [ModelCapability.TEXT_GENERATION], 16385, True, "low", False, "2023-03"),
    ProviderModelInfo("o3", "o3 (Reasoning)", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING, ModelCapability.CODE_GENERATION], 200000, True, "premium", False, "2025-01"),
    ProviderModelInfo("o3-mini", "o3 Mini", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 128000, True, "standard", False, "2025-01"),
    ProviderModelInfo("o1", "o1", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 200000, True, "premium", False, "2024-09"),
    ProviderModelInfo("o1-mini", "o1 Mini", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 128000, True, "standard", False, "2024-09"),
    # Image models
    ProviderModelInfo("dall-e-3", "DALL-E 3", [ModelCapability.IMAGE_GENERATION], None, False, "high", False, "2023-11"),
    ProviderModelInfo("dall-e-2", "DALL-E 2", [ModelCapability.IMAGE_GENERATION], None, False, "standard", False, "2022-11"),
    ProviderModelInfo("gpt-image-1", "GPT Image 1", [ModelCapability.IMAGE_GENERATION], None, False, "high", False, "2024-12"),
    # Audio models
    ProviderModelInfo("tts-1", "TTS 1", [ModelCapability.AUDIO_GENERATION], None, False, "standard", False, "2023-11"),
    ProviderModelInfo("tts-1-hd", "TTS 1 HD", [ModelCapability.AUDIO_GENERATION], None, False, "high", False, "2023-11"),
    ProviderModelInfo("whisper-1", "Whisper 1", [ModelCapability.AUDIO_TRANSCRIPTION], None, False, "standard", False, "2023-03"),
]

# ============== GOOGLE (GEMINI) MODELS ==============

GEMINI_MODELS = [
    # Text models
    ProviderModelInfo("gemini-2.5-pro", "Gemini 2.5 Pro", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING, ModelCapability.IMAGE_UNDERSTANDING], 1000000, True, "high", False, "2025-12"),
    ProviderModelInfo("gemini-2.5-flash", "Gemini 2.5 Flash", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING, ModelCapability.IMAGE_UNDERSTANDING], 1000000, True, "standard", False, "2025-12"),
    ProviderModelInfo("gemini-2.0-flash-exp", "Gemini 2.0 Flash (Experimental)", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 1000000, True, "standard", False, "2024-12"),
    ProviderModelInfo("gemini-1.5-pro", "Gemini 1.5 Pro", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING, ModelCapability.IMAGE_UNDERSTANDING], 2000000, True, "high", False, "2024-05"),
    ProviderModelInfo("gemini-1.5-flash", "Gemini 1.5 Flash", [ModelCapability.TEXT_GENERATION, ModelCapability.IMAGE_UNDERSTANDING], 1000000, True, "standard", False, "2024-05"),
    # Image models
    ProviderModelInfo("imagen-3.0-generate-001", "Imagen 3.0", [ModelCapability.IMAGE_GENERATION], None, False, "high", False, "2024-08"),
    ProviderModelInfo("nano-banana", "Nano Banana", [ModelCapability.IMAGE_GENERATION], None, False, "standard", False, "2024-11"),
    ProviderModelInfo("nano-banana-pro", "Nano Banana Pro", [ModelCapability.IMAGE_GENERATION], None, False, "high", False, "2024-12"),
]

# ============== ANTHROPIC (CLAUDE) MODELS ==============

ANTHROPIC_MODELS = [
    ProviderModelInfo("claude-3-5-sonnet-20241022", "Claude 3.5 Sonnet", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING, ModelCapability.CODE_GENERATION, ModelCapability.IMAGE_UNDERSTANDING], 200000, True, "high", False, "2024-10"),
    ProviderModelInfo("claude-3-opus-20240229", "Claude 3 Opus", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING, ModelCapability.IMAGE_UNDERSTANDING], 200000, True, "premium", False, "2024-02"),
    ProviderModelInfo("claude-3-sonnet-20240229", "Claude 3 Sonnet", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 200000, True, "standard", False, "2024-02"),
    ProviderModelInfo("claude-3-haiku-20240307", "Claude 3 Haiku", [ModelCapability.TEXT_GENERATION], 200000, True, "low", False, "2024-03"),
    ProviderModelInfo("claude-sonnet-4-20250514", "Claude Sonnet 4", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING, ModelCapability.CODE_GENERATION], 200000, True, "high", False, "2025-05"),
]

# ============== DEEPSEEK MODELS ==============

DEEPSEEK_MODELS = [
    ProviderModelInfo("deepseek-chat", "DeepSeek Chat", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 64000, True, "low", False, "2024-11"),
    ProviderModelInfo("deepseek-coder", "DeepSeek Coder", [ModelCapability.TEXT_GENERATION, ModelCapability.CODE_GENERATION], 64000, True, "low", False, "2024-11"),
    ProviderModelInfo("deepseek-reasoner", "DeepSeek Reasoner", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 64000, True, "standard", False, "2025-01"),
]

# ============== REPLICATE MODELS ==============

REPLICATE_MODELS = [
    ProviderModelInfo("stability-ai/sdxl:latest", "Stable Diffusion XL", [ModelCapability.IMAGE_GENERATION], None, False, "standard", False, "2023-07"),
    ProviderModelInfo("black-forest-labs/flux-schnell", "Flux Schnell", [ModelCapability.IMAGE_GENERATION], None, False, "low", False, "2024-08"),
    ProviderModelInfo("black-forest-labs/flux-pro", "Flux Pro", [ModelCapability.IMAGE_GENERATION], None, False, "high", False, "2024-08"),
]

# ============== FAL.AI MODELS ==============

FAL_MODELS = [
    ProviderModelInfo("fal-ai/flux-pro", "Flux Pro", [ModelCapability.IMAGE_GENERATION], None, False, "high", False, "2024-08"),
    ProviderModelInfo("fal-ai/flux-dev", "Flux Dev", [ModelCapability.IMAGE_GENERATION], None, False, "standard", False, "2024-08"),
    ProviderModelInfo("fal-ai/stable-diffusion-xl", "Stable Diffusion XL", [ModelCapability.IMAGE_GENERATION], None, False, "standard", False, "2023-07"),
]

# ============== ELEVENLABS MODELS ==============

ELEVENLABS_MODELS = [
    ProviderModelInfo("eleven_multilingual_v2", "Multilingual v2", [ModelCapability.AUDIO_GENERATION], None, False, "standard", False, "2023-11"),
    ProviderModelInfo("eleven_turbo_v2", "Turbo v2", [ModelCapability.AUDIO_GENERATION], None, False, "low", False, "2024-02"),
    ProviderModelInfo("eleven_turbo_v2_5", "Turbo v2.5", [ModelCapability.AUDIO_GENERATION], None, False, "low", False, "2024-08"),
]

# ============== OLLAMA (Common Models) ==============

OLLAMA_COMMON_MODELS = [
    ProviderModelInfo("llama3.2", "Llama 3.2", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 128000, True, "free", False, "2024-09"),
    ProviderModelInfo("llama3.1", "Llama 3.1", [ModelCapability.TEXT_GENERATION], 128000, True, "free", False, "2024-07"),
    ProviderModelInfo("mistral", "Mistral", [ModelCapability.TEXT_GENERATION], 32000, True, "free", False, "2023-09"),
    ProviderModelInfo("codellama", "Code Llama", [ModelCapability.TEXT_GENERATION, ModelCapability.CODE_GENERATION], 100000, True, "free", False, "2023-08"),
    ProviderModelInfo("phi3", "Phi-3", [ModelCapability.TEXT_GENERATION], 128000, True, "free", False, "2024-04"),
    ProviderModelInfo("qwen2.5", "Qwen 2.5", [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING], 128000, True, "free", False, "2024-11"),
]

# ============== PROVIDER CATALOG ==============

PROVIDER_CATALOG = {
    "openai": {
        "display_name": "OpenAI",
        "logo": "🤖",
        "supports_model_fetch": True,
        "fetch_endpoint": "/v1/models",
        "requires_api_key": True,
        "default_base_url": "https://api.openai.com/v1",
        "models": OPENAI_MODELS,
        "capabilities": [
            ModelCapability.TEXT_GENERATION,
            ModelCapability.REASONING,
            ModelCapability.IMAGE_GENERATION,
            ModelCapability.AUDIO_GENERATION,
            ModelCapability.AUDIO_TRANSCRIPTION,
            ModelCapability.IMAGE_UNDERSTANDING
        ]
    },
    "google": {
        "display_name": "Google (Gemini)",
        "logo": "✨",
        "supports_model_fetch": True,
        "fetch_endpoint": "/v1beta/models",
        "requires_api_key": True,
        "default_base_url": "https://generativelanguage.googleapis.com",
        "models": GEMINI_MODELS,
        "capabilities": [
            ModelCapability.TEXT_GENERATION,
            ModelCapability.REASONING,
            ModelCapability.IMAGE_GENERATION,
            ModelCapability.IMAGE_UNDERSTANDING
        ]
    },
    "anthropic": {
        "display_name": "Anthropic (Claude)",
        "logo": "🧠",
        "supports_model_fetch": False,
        "requires_api_key": True,
        "default_base_url": "https://api.anthropic.com/v1",
        "models": ANTHROPIC_MODELS,
        "capabilities": [
            ModelCapability.TEXT_GENERATION,
            ModelCapability.REASONING,
            ModelCapability.CODE_GENERATION,
            ModelCapability.IMAGE_UNDERSTANDING
        ]
    },
    "deepseek": {
        "display_name": "DeepSeek",
        "logo": "🔍",
        "supports_model_fetch": False,
        "requires_api_key": True,
        "default_base_url": "https://api.deepseek.com/v1",
        "models": DEEPSEEK_MODELS,
        "capabilities": [
            ModelCapability.TEXT_GENERATION,
            ModelCapability.REASONING,
            ModelCapability.CODE_GENERATION
        ]
    },
    "replicate": {
        "display_name": "Replicate",
        "logo": "🔄",
        "supports_model_fetch": False,
        "requires_api_key": True,
        "default_base_url": "https://api.replicate.com",
        "models": REPLICATE_MODELS,
        "capabilities": [
            ModelCapability.IMAGE_GENERATION,
            ModelCapability.VIDEO_GENERATION
        ]
    },
    "fal": {
        "display_name": "Fal.ai",
        "logo": "⚡",
        "supports_model_fetch": False,
        "requires_api_key": True,
        "default_base_url": "https://fal.run",
        "models": FAL_MODELS,
        "capabilities": [
            ModelCapability.IMAGE_GENERATION,
            ModelCapability.VIDEO_GENERATION
        ]
    },
    "elevenlabs": {
        "display_name": "ElevenLabs",
        "logo": "🎙️",
        "supports_model_fetch": True,
        "fetch_endpoint": "/v1/models",
        "requires_api_key": True,
        "default_base_url": "https://api.elevenlabs.io",
        "models": ELEVENLABS_MODELS,
        "capabilities": [
            ModelCapability.AUDIO_GENERATION
        ]
    },
    "ollama": {
        "display_name": "Ollama (Self-Hosted)",
        "logo": "🦙",
        "supports_model_fetch": True,
        "fetch_endpoint": "/api/tags",
        "requires_api_key": False,
        "default_base_url": "http://localhost:11434",
        "models": OLLAMA_COMMON_MODELS,  # Fallback list
        "capabilities": [
            ModelCapability.TEXT_GENERATION,
            ModelCapability.REASONING,
            ModelCapability.CODE_GENERATION
        ],
        "is_self_hosted": True
    },
    "vllm": {
        "display_name": "vLLM (Self-Hosted)",
        "logo": "⚙️",
        "supports_model_fetch": True,
        "fetch_endpoint": "/v1/models",
        "requires_api_key": False,
        "default_base_url": "http://localhost:8000",
        "models": [],  # Must be fetched from user's vLLM instance
        "capabilities": [
            ModelCapability.TEXT_GENERATION,
            ModelCapability.REASONING
        ],
        "is_self_hosted": True
    },
    "comfyui": {
        "display_name": "ComfyUI (Self-Hosted)",
        "logo": "🎨",
        "supports_model_fetch": False,
        "requires_api_key": False,
        "default_base_url": "http://localhost:8188",
        "models": [],  # User-configured
        "capabilities": [
            ModelCapability.IMAGE_GENERATION
        ],
        "is_self_hosted": True
    },
    "custom": {
        "display_name": "Custom OpenAI-Compatible",
        "logo": "🔧",
        "supports_model_fetch": True,
        "fetch_endpoint": "/v1/models",
        "requires_api_key": False,
        "default_base_url": "",
        "models": [],
        "capabilities": [
            ModelCapability.TEXT_GENERATION,
            ModelCapability.IMAGE_GENERATION,
            ModelCapability.AUDIO_GENERATION
        ],
        "is_self_hosted": True
    }
}

def get_provider_info(provider_family: str) -> Optional[Dict]:
    """Get provider metadata"""
    return PROVIDER_CATALOG.get(provider_family)

def get_models_by_provider(provider_family: str) -> List[Dict]:
    """Get curated model list for provider"""
    provider = PROVIDER_CATALOG.get(provider_family)
    if not provider:
        return []
    return [model.to_dict() for model in provider.get("models", [])]

def get_models_by_capability(provider_family: str, capability: ModelCapability) -> List[Dict]:
    """Get models filtered by capability"""
    models = get_models_by_provider(provider_family)
    return [
        model for model in models
        if capability.value in model.get("capabilities", [])
    ]

def capability_to_provider_type(capability: str) -> str:
    """Map capability to provider type for filtering"""
    mapping = {
        ModelCapability.TEXT_GENERATION.value: "research,writing",
        ModelCapability.REASONING.value: "research,writing",
        ModelCapability.CODE_GENERATION.value: "research,writing",
        ModelCapability.IMAGE_GENERATION.value: "image",
        ModelCapability.IMAGE_UNDERSTANDING.value: "research,writing",
        ModelCapability.AUDIO_GENERATION.value: "audio",
        ModelCapability.AUDIO_TRANSCRIPTION.value: "audio",
        ModelCapability.VIDEO_GENERATION.value: "image",
        ModelCapability.EMBEDDINGS.value: "research"
    }
    return mapping.get(capability, "")

def get_models_for_provider_type(provider_family: str, provider_type: str) -> List[Dict]:
    """Get models suitable for a provider type (research, writing, image, audio)"""
    provider = PROVIDER_CATALOG.get(provider_family)
    if not provider:
        return []
    
    # Map provider type to required capabilities
    if provider_type == "research":
        required_caps = [ModelCapability.TEXT_GENERATION, ModelCapability.REASONING]
    elif provider_type == "writing":
        required_caps = [ModelCapability.TEXT_GENERATION]
    elif provider_type == "image":
        required_caps = [ModelCapability.IMAGE_GENERATION]
    elif provider_type == "audio":
        required_caps = [ModelCapability.AUDIO_GENERATION, ModelCapability.AUDIO_TRANSCRIPTION]
    else:
        return [model.to_dict() for model in provider.get("models", [])]
    
    # Filter models that have at least one required capability
    filtered = []
    for model in provider.get("models", []):
        model_caps = set(model.capabilities)
        if any(cap in model_caps for cap in required_caps):
            filtered.append(model.to_dict())
    
    return filtered
