"""SignalForge - Workspace Routes"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Optional

from models import User, WorkspaceCreate, Workspace
from auth import get_current_active_user
from services import WorkspaceService

router = APIRouter(prefix="/api/workspaces", tags=["Workspaces"])

@router.post("", response_model=dict)
async def create_workspace(
    workspace_data: WorkspaceCreate,
    current_user: User = Depends(get_current_active_user)
):
    """Çalışma alanı oluştur"""
    workspace = await WorkspaceService.create_workspace(
        workspace_data, current_user.id
    )
    return {
        "id": workspace.id,
        "name": workspace.name,
        "description": workspace.description,
        "owner_id": workspace.owner_id,
        "created_at": workspace.created_at
    }

@router.get("/{workspace_id}")
async def get_workspace(
    workspace_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Çalışma alanı detayı"""
    # Check access
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu çalışma alanına erişim yetkiniz yok"
        )
    
    workspace = await WorkspaceService.get_workspace(workspace_id)
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Çalışma alanı bulunamadı"
        )
    
    return {
        "id": workspace.id,
        "name": workspace.name,
        "description": workspace.description,
        "owner_id": workspace.owner_id,
        "settings": workspace.settings,
        "created_at": workspace.created_at
    }

@router.put("/{workspace_id}")
async def update_workspace(
    workspace_id: str,
    update_data: dict,
    current_user: User = Depends(get_current_active_user)
):
    """Çalışma alanı güncelle"""
    workspace = await WorkspaceService.get_workspace(workspace_id)
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Çalışma alanı bulunamadı"
        )
    
    # Only owner can update
    if workspace.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sadece sahip güncelleyebilir"
        )
    
    # Filter allowed fields
    allowed_fields = ["name", "description", "settings"]
    filtered_data = {k: v for k, v in update_data.items() if k in allowed_fields}
    
    updated = await WorkspaceService.update_workspace(workspace_id, filtered_data)
    return {"status": "success", "workspace_id": updated.id}

@router.get("/{workspace_id}/members")
async def get_workspace_members(
    workspace_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Çalışma alanı üyeleri"""
    has_access = await WorkspaceService.check_user_access(workspace_id, current_user.id)
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Erişim yetkiniz yok"
        )
    
    members = await WorkspaceService.get_members(workspace_id)
    return [{"id": m.id, "user_id": m.user_id, "role": m.role} for m in members]
