"""SignalForge - Story Routes (Clusters & Verification)"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import Optional
from pydantic import BaseModel

from models import User, ItemStatus, VerificationStatus
from auth import get_current_active_user
from services import (
    ClusteringService, VerificationService, IngestionService, WorkspaceService
)

router = APIRouter(prefix="/api/stories", tags=["Stories"])

class ManualReviewRequest(BaseModel):
    approved: bool
    notes: Optional[str] = None

@router.get("/items")
async def list_ingested_items(
    workspace_id: str,
    item_status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user)
):
    """Toplanan içerikleri listele"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    status_filter = ItemStatus(item_status) if item_status else None
    items = await IngestionService.get_ingested_items(
        workspace_id, status_filter, limit, skip
    )
    
    return [
        {
            "id": item.id,
            "title": item.title,
            "excerpt": item.excerpt,
            "source_name": item.source_name,
            "source_type": item.source_type,
            "category": item.category,
            "status": item.status,
            "cluster_id": item.cluster_id,
            "discovered_at": item.discovered_at,
            "published_at": item.published_at
        }
        for item in items
    ]

@router.get("/clusters")
async def list_clusters(
    workspace_id: str,
    cluster_status: Optional[str] = None,
    verification_status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user)
):
    """Kümeleri listele"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    item_status = ItemStatus(cluster_status) if cluster_status else None
    ver_status = VerificationStatus(verification_status) if verification_status else None
    
    clusters = await ClusteringService.get_clusters(
        workspace_id, item_status, ver_status, limit, skip
    )
    
    return [
        {
            "id": c.id,
            "title": c.title,
            "summary": c.summary,
            "main_category": c.main_category,
            "keywords": c.keywords,
            "item_count": c.item_count,
            "trend_score": c.trend_score,
            "trust_score": c.trust_score,
            "risk_level": c.risk_level,
            "status": c.status,
            "verification_status": c.verification_status,
            "created_at": c.created_at
        }
        for c in clusters
    ]

@router.get("/clusters/{cluster_id}")
async def get_cluster(
    cluster_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Küme detayı"""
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
    
    # Get cluster items
    from database import ingested_items_collection
    items_docs = await ingested_items_collection.find(
        {"cluster_id": cluster_id}
    ).to_list(100)
    
    return {
        "cluster": {
            "id": cluster.id,
            "title": cluster.title,
            "summary": cluster.summary,
            "main_category": cluster.main_category,
            "keywords": cluster.keywords,
            "named_entities": [e.model_dump() for e in cluster.named_entities],
            "item_count": cluster.item_count,
            "scores": cluster.scores.model_dump(),
            "trend_score": cluster.trend_score,
            "trust_score": cluster.trust_score,
            "risk_level": cluster.risk_level,
            "status": cluster.status,
            "verification_status": cluster.verification_status,
            "recommended_platforms": cluster.recommended_platforms,
            "created_at": cluster.created_at
        },
        "items": [
            {
                "id": item["id"],
                "title": item["title"],
                "source_name": item["source_name"],
                "canonical_url": item["canonical_url"],
                "discovered_at": item["discovered_at"]
            }
            for item in items_docs
        ]
    }

@router.post("/run-clustering")
async def run_clustering(
    workspace_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Kümeleme işlemi çalıştır"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    results = await ClusteringService.cluster_new_items(workspace_id)
    return results

@router.post("/clusters/{cluster_id}/verify")
async def verify_cluster(
    cluster_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Küme doğrulaması yap"""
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
    
    record = await VerificationService.verify_cluster(cluster_id)
    return {
        "status": record.status,
        "independent_source_count": record.independent_source_count,
        "requires_manual_review": record.requires_manual_review,
        "auto_publish_allowed": record.auto_publish_allowed,
        "risk_flags": record.risk_flags
    }

@router.post("/clusters/{cluster_id}/review")
async def manual_review_cluster(
    cluster_id: str,
    review: ManualReviewRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Küme manuel inceleme"""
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
    
    record = await VerificationService.manual_review(
        cluster_id, current_user.id, review.approved, review.notes
    )
    
    return {
        "status": record.status,
        "reviewer_id": record.reviewer_id,
        "verified_at": record.verified_at
    }

@router.post("/run-verification")
async def run_verification(
    workspace_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Doğrulama döngüsü çalıştır"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    results = await VerificationService.run_verification_cycle(workspace_id)
    return results
