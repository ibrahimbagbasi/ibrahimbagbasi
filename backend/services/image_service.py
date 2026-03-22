"""SignalForge - Image Generation Service (Gemini Nano Banana)"""
import os
import base64
import asyncio
from datetime import datetime
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

from database import generated_assets_collection, story_clusters_collection
from models import (
    GeneratedAsset, StoryCluster, VisualStyle, ContentCategory, generate_uuid
)

load_dotenv()

# Gemini Integration
try:
    from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("Warning: emergentintegrations not available for image generation")


class ImageGenerationService:
    """Görsel üretim servisi - Gemini Nano Banana"""
    
    # Aspect ratios for different platforms
    ASPECT_RATIOS = {
        "x_landscape": {"ratio": "16:9", "width": 1200, "height": 675},
        "instagram_square": {"ratio": "1:1", "width": 1080, "height": 1080},
        "instagram_portrait": {"ratio": "4:5", "width": 1080, "height": 1350},
        "tiktok_vertical": {"ratio": "9:16", "width": 1080, "height": 1920},
    }
    
    # Style prompts for different categories (Turkish context)
    CATEGORY_STYLE_GUIDES = {
        ContentCategory.POLITICS: {
            "style": "editorial, symbolic, professional news photography style",
            "mood": "sober, serious, trustworthy",
            "avoid": "provocative, misleading, partisan symbols"
        },
        ContentCategory.WORLD: {
            "style": "international news editorial, global perspective",
            "mood": "informative, balanced, professional",
            "avoid": "stereotypes, offensive imagery"
        },
        ContentCategory.TECH: {
            "style": "modern, sleek, futuristic technology visualization",
            "mood": "innovative, clean, forward-looking",
            "avoid": "cluttered, outdated tech imagery"
        },
        ContentCategory.FINANCE: {
            "style": "abstract data visualization, financial graphics",
            "mood": "professional, clean, trustworthy",
            "avoid": "gambling imagery, misleading charts"
        },
        ContentCategory.SPORTS: {
            "style": "dynamic action, sports energy, athletic",
            "mood": "energetic, exciting, competitive",
            "avoid": "violence, controversial gestures"
        },
        ContentCategory.ENTERTAINMENT: {
            "style": "stylish pop culture, vibrant editorial",
            "mood": "engaging, colorful, trendy",
            "avoid": "inappropriate content, copyright issues"
        },
        ContentCategory.HEALTH: {
            "style": "clean medical illustration, wellness imagery",
            "mood": "calming, professional, trustworthy",
            "avoid": "graphic medical images, fear-inducing"
        },
        ContentCategory.SCIENCE: {
            "style": "scientific visualization, discovery imagery",
            "mood": "wonder, educational, precise",
            "avoid": "pseudoscience, misleading representations"
        },
        ContentCategory.LOCAL: {
            "style": "community focused, Turkish urban/rural scenes",
            "mood": "relatable, authentic, local",
            "avoid": "stereotypes, negative portrayals"
        },
        ContentCategory.OTHER: {
            "style": "general news editorial, professional",
            "mood": "neutral, informative",
            "avoid": "controversial, inappropriate"
        }
    }
    
    @staticmethod
    def build_image_prompt(
        cluster: StoryCluster,
        style: VisualStyle,
        aspect_ratio_key: str = "x_landscape"
    ) -> Dict[str, str]:
        """Görsel prompt'u oluştur"""
        category_guide = ImageGenerationService.CATEGORY_STYLE_GUIDES.get(
            cluster.main_category,
            ImageGenerationService.CATEGORY_STYLE_GUIDES[ContentCategory.OTHER]
        )
        
        # Build base prompt
        base_prompt = f"""Create a professional news editorial image for the following topic:

Topic: {cluster.title}
Category: {cluster.main_category.value}
Keywords: {', '.join(cluster.keywords[:5])}

Style Guidelines:
- Visual Style: {category_guide['style']}
- Mood: {category_guide['mood']}
- Aspect Ratio: {ImageGenerationService.ASPECT_RATIOS[aspect_ratio_key]['ratio']}

Requirements:
- Professional news quality
- No text overlays unless specifically designed
- Symbolic representation, not literal recreation
- Suitable for Turkish news audience
- Editorial photography aesthetic
"""
        
        negative_prompt = f"""Avoid:
- {category_guide['avoid']}
- Copyrighted logos or trademarks
- Real identifiable faces unless public figures in appropriate context
- Misleading or fake imagery
- Low quality, blurry, pixelated
- Text in image
- Watermarks
"""
        
        return {
            "prompt": base_prompt,
            "negative_prompt": negative_prompt
        }
    
    @staticmethod
    async def generate_image(
        cluster: StoryCluster,
        aspect_ratio_key: str = "x_landscape",
        style: VisualStyle = VisualStyle.EDITORIAL
    ) -> Optional[GeneratedAsset]:
        """Gemini Nano Banana ile görsel üret"""
        
        if not GEMINI_AVAILABLE:
            return await ImageGenerationService._create_fallback_asset(
                cluster, aspect_ratio_key, style, "Library not available"
            )
        
        api_key = os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            return await ImageGenerationService._create_fallback_asset(
                cluster, aspect_ratio_key, style, "API key not configured"
            )
        
        prompts = ImageGenerationService.build_image_prompt(cluster, style, aspect_ratio_key)
        dimensions = ImageGenerationService.ASPECT_RATIOS[aspect_ratio_key]
        
        try:
            chat = LlmChat(
                api_key=api_key,
                session_id=f"image-{cluster.id}-{aspect_ratio_key}",
                system_message="You are a professional news image generator."
            )
            chat.with_model("gemini", "gemini-3-pro-image-preview").with_params(
                modalities=["image", "text"]
            )
            
            msg = UserMessage(text=prompts["prompt"])
            text_response, images = await chat.send_message_multimodal_response(msg)
            
            if images and len(images) > 0:
                # Save the generated image
                image_data = images[0]
                
                asset = GeneratedAsset(
                    id=generate_uuid(),
                    cluster_id=cluster.id,
                    workspace_id=cluster.workspace_id,
                    asset_type="image",
                    prompt=prompts["prompt"],
                    negative_prompt=prompts["negative_prompt"],
                    style_tag=style,
                    aspect_ratio=dimensions["ratio"],
                    dimensions={"width": dimensions["width"], "height": dimensions["height"]},
                    asset_base64=image_data.get("data", "")[:100] + "...",  # Store truncated for reference
                    is_fallback=False,
                    generation_metadata={
                        "model": "gemini-3-pro-image-preview",
                        "text_response": text_response[:200] if text_response else None,
                        "generated_at": datetime.utcnow().isoformat()
                    }
                )
                
                # In production, save full image to storage and store URL
                # For now, we note that image was generated successfully
                asset.asset_url = f"/api/assets/{asset.id}/image"  # Placeholder URL
                
                await generated_assets_collection.insert_one(asset.model_dump())
                return asset
            else:
                return await ImageGenerationService._create_fallback_asset(
                    cluster, aspect_ratio_key, style, "No images generated"
                )
                
        except Exception as e:
            print(f"Image generation error: {e}")
            return await ImageGenerationService._create_fallback_asset(
                cluster, aspect_ratio_key, style, str(e)
            )
    
    @staticmethod
    async def _create_fallback_asset(
        cluster: StoryCluster,
        aspect_ratio_key: str,
        style: VisualStyle,
        error_reason: str
    ) -> GeneratedAsset:
        """Fallback grafik asset oluştur"""
        dimensions = ImageGenerationService.ASPECT_RATIOS[aspect_ratio_key]
        
        asset = GeneratedAsset(
            id=generate_uuid(),
            cluster_id=cluster.id,
            workspace_id=cluster.workspace_id,
            asset_type="fallback_graphic",
            prompt=f"Fallback for: {cluster.title}",
            style_tag=style,
            aspect_ratio=dimensions["ratio"],
            dimensions={"width": dimensions["width"], "height": dimensions["height"]},
            is_fallback=True,
            generation_metadata={
                "fallback_reason": error_reason,
                "category": cluster.main_category.value,
                "title": cluster.title,
                "template": "branded_news_card"
            }
        )
        
        await generated_assets_collection.insert_one(asset.model_dump())
        return asset
    
    @staticmethod
    async def generate_platform_assets(
        cluster: StoryCluster,
        platforms: List[str] = None
    ) -> Dict[str, GeneratedAsset]:
        """Platform bazlı görseller üret"""
        if platforms is None:
            platforms = ["x"]
        
        assets = {}
        
        platform_aspect_map = {
            "x": "x_landscape",
            "instagram": "instagram_square",
            "instagram_portrait": "instagram_portrait",
            "tiktok": "tiktok_vertical"
        }
        
        for platform in platforms:
            aspect_key = platform_aspect_map.get(platform, "x_landscape")
            asset = await ImageGenerationService.generate_image(
                cluster, aspect_key
            )
            if asset:
                assets[platform] = asset
        
        return assets
    
    @staticmethod
    async def get_assets(
        workspace_id: str,
        cluster_id: Optional[str] = None,
        limit: int = 50
    ) -> List[GeneratedAsset]:
        """Asset'leri getir"""
        query = {"workspace_id": workspace_id}
        if cluster_id:
            query["cluster_id"] = cluster_id
        
        docs = await generated_assets_collection.find(query).sort(
            "created_at", -1
        ).limit(limit).to_list(limit)
        
        return [GeneratedAsset(**d) for d in docs]
    
    @staticmethod
    async def get_asset(asset_id: str) -> Optional[GeneratedAsset]:
        """Asset getir"""
        doc = await generated_assets_collection.find_one({"id": asset_id})
        return GeneratedAsset(**doc) if doc else None
