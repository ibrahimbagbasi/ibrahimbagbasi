"""SignalForge - Authentication Routes"""
from datetime import timedelta
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel

from models import UserCreate, UserResponse, Token, LoginRequest
from auth import (
    verify_password, create_access_token, get_current_active_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from services import UserService, WorkspaceService
from models import User, WorkspaceCreate

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

class RegisterRequest(BaseModel):
    email: str
    password: str
    name: str
    workspace_name: str = "Varsayılan Çalışma Alanı"

@router.post("/register", response_model=Token)
async def register(request: RegisterRequest):
    """Yeni kullanıcı kaydı"""
    try:
        # Create user
        user = await UserService.create_user(UserCreate(
            email=request.email,
            password=request.password,
            name=request.name
        ))
        
        # Create default workspace
        await WorkspaceService.create_workspace(
            WorkspaceCreate(name=request.workspace_name),
            owner_id=user.id
        )
        
        # Generate token
        access_token = create_access_token(
            data={"sub": user.id},
            expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        return Token(access_token=access_token)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/login", response_model=Token)
async def login(request: LoginRequest):
    """Kullanıcı girişi"""
    user = await UserService.get_user_by_email(request.email)
    
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz e-posta veya şifre",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Hesap devre dışı"
        )
    
    access_token = create_access_token(
        data={"sub": user.id},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return Token(access_token=access_token)

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """Mevcut kullanıcı bilgisi"""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        language=current_user.language,
        timezone=current_user.timezone,
        is_active=current_user.is_active,
        is_superadmin=current_user.is_superadmin,
        created_at=current_user.created_at
    )

@router.get("/workspaces")
async def get_user_workspaces(current_user: User = Depends(get_current_active_user)):
    """Kullanıcının çalışma alanları"""
    workspaces = await UserService.get_user_workspaces(current_user.id)
    return [{"id": w.id, "name": w.name, "is_owner": w.owner_id == current_user.id} for w in workspaces]
