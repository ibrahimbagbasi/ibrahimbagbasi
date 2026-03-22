"""SignalForge - Source Routes"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import Optional, List

from models import User, SourceCreate, Source, SourceType, ContentCategory
from auth import get_current_active_user
from services import SourceService, IngestionService, WorkspaceService

router = APIRouter(prefix="/api/sources", tags=["Sources"])

@router.post("")
async def create_source(
    source_data: SourceCreate,
    current_user: User = Depends(get_current_active_user)
):
    """Yeni kaynak oluştur"""
    # Check workspace access
    has_access = await WorkspaceService.check_user_access(
        source_data.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Çalışma alanına erişim yetkiniz yok"
        )
    
    source = await SourceService.create_source(source_data)
    return {
        "id": source.id,
        "name": source.name,
        "source_type": source.source_type,
        "url": source.url,
        "is_active": source.is_active
    }

@router.get("")
async def list_sources(
    workspace_id: str,
    active_only: bool = False,
    current_user: User = Depends(get_current_active_user)
):
    """Kaynakları listele"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    sources = await SourceService.get_workspace_sources(workspace_id, active_only)
    return [
        {
            "id": s.id,
            "name": s.name,
            "source_type": s.source_type,
            "url": s.url,
            "language": s.language,
            "region": s.region,
            "categories": s.categories,
            "trust_score": s.trust_score,
            "is_active": s.is_active,
            "last_fetched_at": s.last_fetched_at,
            "items_fetched_total": s.items_fetched_total,
            "fetch_error_count": s.fetch_error_count
        }
        for s in sources
    ]

@router.get("/{source_id}")
async def get_source(
    source_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Kaynak detayı"""
    source = await SourceService.get_source(source_id)
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kaynak bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        source.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    return source

@router.put("/{source_id}")
async def update_source(
    source_id: str,
    update_data: dict,
    current_user: User = Depends(get_current_active_user)
):
    """Kaynak güncelle"""
    source = await SourceService.get_source(source_id)
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kaynak bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        source.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    # Filter allowed fields
    allowed_fields = [
        "name", "url", "description", "language", "region",
        "categories", "trust_score", "is_active", "fetch_interval_minutes",
        "keywords", "exclude_keywords"
    ]
    filtered_data = {k: v for k, v in update_data.items() if k in allowed_fields}
    
    updated = await SourceService.update_source(source_id, filtered_data)
    return {"status": "success", "source_id": updated.id}

@router.delete("/{source_id}")
async def delete_source(
    source_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Kaynak sil"""
    source = await SourceService.get_source(source_id)
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kaynak bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        source.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    await SourceService.delete_source(source_id)
    return {"status": "success"}

@router.post("/{source_id}/fetch")
async def fetch_source(
    source_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Kaynağı manuel fetch et"""
    source = await SourceService.get_source(source_id)
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kaynak bulunamadı"
        )
    
    has_access = await WorkspaceService.check_user_access(
        source.workspace_id, current_user.id
    )
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    count = await IngestionService.process_source(source, source.workspace_id)
    return {"status": "success", "items_fetched": count}

@router.post("/run-ingestion")
async def run_ingestion(
    workspace_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """İngestion döngüsü çalıştır"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    results = await IngestionService.run_ingestion_cycle(workspace_id)
    return results
