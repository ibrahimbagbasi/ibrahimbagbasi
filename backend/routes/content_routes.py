"""SignalForge - Content Generation Routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Optional
from pydantic import BaseModel

from models import User, Platform, ItemStatus
from auth import get_current_active_user
from services import (
    ContentGenerationService, ImageGenerationService, AudioService,
    ClusteringService, WorkspaceService, AccountService, BrandService
)

router = APIRouter(prefix="/api/content", tags=["Content Generation"])

class GeneratePostRequest(BaseModel):
    cluster_id: str
    account_id: str
    post_type: str = "single"  # single, thread

class GenerateImageRequest(BaseModel):
    cluster_id: str
    aspect_ratio: str = "x_landscape"

class GenerateAudioRequest(BaseModel):
    cluster_id: str
    duration_seconds: int = 30

@router.post("/generate-post")
async def generate_post(
    request: GeneratePostRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Küme için post üret"""
    # Get cluster
    cluster = await ClusteringService.get_cluster(request.cluster_id)
    if not cluster:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Küme bulunamadı"
        )
    
    # Check access
    has_access = await WorkspaceService.check_user_access(
        cluster.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    # Get account and brand
    account = await AccountService.get_account(request.account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hesap bulunamadı"
        )
    
    brand = await BrandService.get_brand(account.brand_id)
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marka bulunamadı"
        )
    
    # Generate post
    post = await ContentGenerationService.generate_x_post(
        cluster, account, brand, request.post_type
    )
    
    return {
        "id": post.id,
        "platform": post.platform,
        "post_type": post.post_type,
        "main_text": post.main_text,
        "hook_line": post.hook_line,
        "hashtags": post.hashtags,
        "thread_posts": post.thread_posts if request.post_type == "thread" else None,
        "status": post.status,
        "created_at": post.created_at
    }

@router.get("/posts")
async def list_posts(
    workspace_id: str,
    post_status: Optional[str] = None,
    platform: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user)
):
    """Üretilen postları listele"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    status_filter = ItemStatus(post_status) if post_status else None
    platform_filter = Platform(platform) if platform else None
    
    posts = await ContentGenerationService.get_generated_posts(
        workspace_id, status_filter, platform_filter, limit
    )
    
    return [
        {
            "id": p.id,
            "cluster_id": p.cluster_id,
            "platform": p.platform,
            "post_type": p.post_type,
            "main_text": p.main_text[:200],
            "hook_line": p.hook_line,
            "hashtags": p.hashtags,
            "status": p.status,
            "scheduled_at": p.scheduled_at,
            "published_at": p.published_at,
            "created_at": p.created_at
        }
        for p in posts
    ]

@router.get("/posts/{post_id}")
async def get_post(
    post_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Post detayı"""
    post = await ContentGenerationService.get_post(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        post.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    return {
        "id": post.id,
        "cluster_id": post.cluster_id,
        "account_id": post.account_id,
        "platform": post.platform,
        "post_type": post.post_type,
        "main_text": post.main_text,
        "hook_line": post.hook_line,
        "hashtags": post.hashtags,
        "cta_text": post.cta_text,
        "thread_posts": post.thread_posts,
        "variants": [v.model_dump() for v in post.variants],
        "status": post.status,
        "discoverability_score": post.discoverability_score,
        "scheduled_at": post.scheduled_at,
        "published_at": post.published_at,
        "generation_metadata": post.generation_metadata,
        "created_at": post.created_at
    }

@router.put("/posts/{post_id}")
async def update_post(
    post_id: str,
    update_data: dict,
    current_user: User = Depends(get_current_active_user)
):
    """Post güncelle"""
    post = await ContentGenerationService.get_post(post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        post.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    # Update allowed fields
    from database import generated_posts_collection
    from datetime import datetime
    
    allowed_fields = ["main_text", "hook_line", "hashtags", "cta_text", "thread_posts"]
    filtered_data = {k: v for k, v in update_data.items() if k in allowed_fields}
    filtered_data["updated_at"] = datetime.utcnow()
    
    await generated_posts_collection.update_one(
        {"id": post_id},
        {"$set": filtered_data}
    )
    
    return {"status": "success", "post_id": post_id}

@router.post("/generate-image")
async def generate_image(
    request: GenerateImageRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Küme için görsel üret"""
    cluster = await ClusteringService.get_cluster(request.cluster_id)
    if not cluster:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Küme bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        cluster.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    asset = await ImageGenerationService.generate_image(
        cluster, request.aspect_ratio
    )
    
    return {
        "id": asset.id,
        "asset_type": asset.asset_type,
        "aspect_ratio": asset.aspect_ratio,
        "dimensions": asset.dimensions,
        "is_fallback": asset.is_fallback,
        "asset_url": asset.asset_url,
        "created_at": asset.created_at
    }

@router.get("/assets")
async def list_assets(
    workspace_id: str,
    cluster_id: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user)
):
    """Görselleri listele"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    assets = await ImageGenerationService.get_assets(workspace_id, cluster_id, limit)
    
    return [
        {
            "id": a.id,
            "cluster_id": a.cluster_id,
            "asset_type": a.asset_type,
            "aspect_ratio": a.aspect_ratio,
            "dimensions": a.dimensions,
            "is_fallback": a.is_fallback,
            "asset_url": a.asset_url,
            "created_at": a.created_at
        }
        for a in assets
    ]

@router.post("/generate-audio-script")
async def generate_audio_script(
    request: GenerateAudioRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Küme için ses scripti üret"""
    cluster = await ClusteringService.get_cluster(request.cluster_id)
    if not cluster:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Küme bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        cluster.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    audio = await AudioService.generate_voiceover_script(
        cluster, request.duration_seconds
    )
    
    return {
        "id": audio.id,
        "audio_type": audio.audio_type,
        "voice_style": audio.voice_style,
        "script": audio.script,
        "duration_seconds": audio.duration_seconds,
        "pace_recommendation": audio.pace_recommendation,
        "music_mood": audio.music_mood,
        "subtitle_timing": audio.subtitle_timing,
        "retention_cues": audio.retention_cues
    }

@router.get("/audio-strategy/{cluster_id}")
async def get_audio_strategy(
    cluster_id: str,
    platform: str = "x",
    current_user: User = Depends(get_current_active_user)
):
    """Küme için ses stratejisi önerisi"""
    cluster = await ClusteringService.get_cluster(cluster_id)
    if not cluster:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Küme bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        cluster.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    strategy = AudioService.recommend_audio_strategy(cluster, platform)
    return strategy
