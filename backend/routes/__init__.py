"""SignalForge - Routes Package"""
from .auth_routes import router as auth_router
from .workspace_routes import router as workspace_router
from .source_routes import router as source_router
from .story_routes import router as story_router
from .content_routes import router as content_router
from .schedule_routes import router as schedule_router
from .brand_routes import router as brand_router
from .analytics_routes import router as analytics_router

__all__ = [
    'auth_router',
    'workspace_router',
    'source_router',
    'story_router',
    'content_router',
    'schedule_router',
    'brand_router',
    'analytics_router'
]
