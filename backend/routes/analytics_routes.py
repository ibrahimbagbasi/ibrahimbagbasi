"""SignalForge - Analytics Routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Optional

from models import User
from auth import get_current_active_user
from services import AnalyticsService, WorkspaceService

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/dashboard")
async def get_dashboard(
    workspace_id: str,
    days: int = 7,
    current_user: User = Depends(get_current_active_user)
):
    """Dashboard verileri"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    data = await AnalyticsService.get_workspace_dashboard(workspace_id, days)
    return data

@router.get("/sources")
async def get_source_performance(
    workspace_id: str,
    days: int = 30,
    current_user: User = Depends(get_current_active_user)
):
    """Kaynak performansı"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    data = await AnalyticsService.get_source_performance(workspace_id, days)
    return data

@router.get("/posting")
async def get_posting_performance(
    workspace_id: str,
    account_id: Optional[str] = None,
    days: int = 30,
    current_user: User = Depends(get_current_active_user)
):
    """Yayın performansı"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    data = await AnalyticsService.get_posting_performance(workspace_id, account_id, days)
    return data

@router.get("/top-content")
async def get_top_content(
    workspace_id: str,
    metric: str = "engagement_rate",
    limit: int = 10,
    current_user: User = Depends(get_current_active_user)
):
    """En iyi içerikler"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    data = await AnalyticsService.get_top_performing_content(workspace_id, metric, limit)
    return data

@router.get("/trends")
async def get_trends(
    workspace_id: str,
    days: int = 7,
    current_user: User = Depends(get_current_active_user)
):
    """Trend analizi"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    data = await AnalyticsService.get_trend_analysis(workspace_id, days)
    return data
