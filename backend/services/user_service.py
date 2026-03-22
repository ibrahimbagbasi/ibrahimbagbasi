"""SignalForge - User & Workspace Service"""
from datetime import datetime
from typing import Optional, List
from database import (
    users_collection, workspaces_collection, workspace_members_collection
)
from models import (
    User, UserCreate, UserResponse, Workspace, WorkspaceCreate, 
    WorkspaceMember, UserRole, generate_uuid
)
from auth import get_password_hash

class UserService:
    @staticmethod
    async def create_user(user_data: UserCreate) -> User:
        """Yeni kullanıcı oluştur"""
        existing = await users_collection.find_one({"email": user_data.email})
        if existing:
            raise ValueError("Bu e-posta adresi zaten kayıtlı")
        
        # Check if this is the first user (auto-superadmin)
        user_count = await users_collection.count_documents({})
        is_first_user = user_count == 0
        
        user = User(
            id=generate_uuid(),
            email=user_data.email,
            name=user_data.name,
            language=user_data.language,
            timezone=user_data.timezone,
            hashed_password=get_password_hash(user_data.password),
            is_superadmin=is_first_user  # First user is automatically superadmin
        )
        await users_collection.insert_one(user.model_dump())
        
        if is_first_user:
            print(f"✅ First user created as superadmin: {user.email}")
        
        return user
    
    @staticmethod
    async def get_user_by_email(email: str) -> Optional[User]:
        """E-posta ile kullanıcı bul"""
        doc = await users_collection.find_one({"email": email})
        return User(**doc) if doc else None
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[User]:
        """ID ile kullanıcı bul"""
        doc = await users_collection.find_one({"id": user_id})
        return User(**doc) if doc else None
    
    @staticmethod
    async def update_user(user_id: str, update_data: dict) -> Optional[User]:
        """Kullanıcı güncelle"""
        update_data["updated_at"] = datetime.utcnow()
        await users_collection.update_one(
            {"id": user_id}, 
            {"$set": update_data}
        )
        return await UserService.get_user_by_id(user_id)
    
    @staticmethod
    async def get_user_workspaces(user_id: str) -> List[Workspace]:
        """Kullanıcının çalışma alanlarını getir"""
        # Owned workspaces
        owned = await workspaces_collection.find({"owner_id": user_id}).to_list(100)
        
        # Member workspaces
        memberships = await workspace_members_collection.find({"user_id": user_id}).to_list(100)
        member_workspace_ids = [m["workspace_id"] for m in memberships]
        
        member_workspaces = []
        if member_workspace_ids:
            member_workspaces = await workspaces_collection.find(
                {"id": {"$in": member_workspace_ids}}
            ).to_list(100)
        
        all_workspaces = owned + [w for w in member_workspaces if w["id"] not in [o["id"] for o in owned]]
        return [Workspace(**w) for w in all_workspaces]


class WorkspaceService:
    @staticmethod
    async def create_workspace(workspace_data: WorkspaceCreate, owner_id: str) -> Workspace:
        """Çalışma alanı oluştur"""
        workspace = Workspace(
            id=generate_uuid(),
            name=workspace_data.name,
            description=workspace_data.description,
            default_language=workspace_data.default_language,
            default_timezone=workspace_data.default_timezone,
            owner_id=owner_id,
            settings={
                "automation_enabled": True,
                "default_risk_level": "low",
                "verification_required": True,
                "manual_review_categories": ["politics", "health", "crisis"]
            }
        )
        await workspaces_collection.insert_one(workspace.model_dump())
        
        # Add owner as admin member
        member = WorkspaceMember(
            id=generate_uuid(),
            workspace_id=workspace.id,
            user_id=owner_id,
            role=UserRole.ADMIN
        )
        await workspace_members_collection.insert_one(member.model_dump())
        
        return workspace
    
    @staticmethod
    async def get_workspace(workspace_id: str) -> Optional[Workspace]:
        """Çalışma alanı getir"""
        doc = await workspaces_collection.find_one({"id": workspace_id})
        return Workspace(**doc) if doc else None
    
    @staticmethod
    async def update_workspace(workspace_id: str, update_data: dict) -> Optional[Workspace]:
        """Çalışma alanı güncelle"""
        update_data["updated_at"] = datetime.utcnow()
        await workspaces_collection.update_one(
            {"id": workspace_id},
            {"$set": update_data}
        )
        return await WorkspaceService.get_workspace(workspace_id)
    
    @staticmethod
    async def add_member(
        workspace_id: str, user_id: str, role: UserRole = UserRole.VIEWER
    ) -> WorkspaceMember:
        """Çalışma alanına üye ekle"""
        existing = await workspace_members_collection.find_one({
            "workspace_id": workspace_id,
            "user_id": user_id
        })
        if existing:
            raise ValueError("Kullanıcı zaten üye")
        
        member = WorkspaceMember(
            id=generate_uuid(),
            workspace_id=workspace_id,
            user_id=user_id,
            role=role
        )
        await workspace_members_collection.insert_one(member.model_dump())
        return member
    
    @staticmethod
    async def get_members(workspace_id: str) -> List[WorkspaceMember]:
        """Çalışma alanı üyelerini getir"""
        docs = await workspace_members_collection.find(
            {"workspace_id": workspace_id}
        ).to_list(100)
        return [WorkspaceMember(**d) for d in docs]
    
    @staticmethod
    async def check_user_access(workspace_id: str, user_id: str) -> bool:
        """Kullanıcının erişimini kontrol et"""
        workspace = await WorkspaceService.get_workspace(workspace_id)
        if not workspace:
            return False
        if workspace.owner_id == user_id:
            return True
        member = await workspace_members_collection.find_one({
            "workspace_id": workspace_id,
            "user_id": user_id
        })
        return member is not None
