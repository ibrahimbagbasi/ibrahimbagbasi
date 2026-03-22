"""
SignalForge AI News Engine - Main Server
Production-ready AI agent platform for autonomous news discovery, 
verification, content generation, and cross-platform publishing.
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from database import init_indexes, get_database_stats
from routes import (
    auth_router, workspace_router, source_router, story_router,
    content_router, schedule_router, brand_router, analytics_router
)
from routes.system_routes import router as system_router
from routes.integration_routes import router as integration_router
from routes.ai_provider_routes import router as ai_provider_router
from routes.oauth_routes import router as oauth_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    print("🚀 SignalForge AI News Engine başlatılıyor...")
    await init_indexes()
    print("✅ Veritabanı indeksleri oluşturuldu")
    yield
    # Shutdown
    print("👋 SignalForge kapatılıyor...")

app = FastAPI(
    title="SignalForge AI News Engine",
    description="""
    ## 🚀 SignalForge - Yapay Zeka Destekli Haber Motoru
    
    Otonom haber keşfi, doğrulama, içerik üretimi ve çoklu platform yayınlama platformu.
    
    ### Özellikler:
    - 📡 Kaynak toplama (RSS, Google News)
    - 🔍 Haber kümeleme ve deduplikasyon
    - ✅ Otomatik doğrulama ve güvenlik kontrolleri
    - ✍️ Türkçe içerik üretimi (GPT)
    - 🖼️ Görsel üretimi (Gemini Nano Banana)
    - 🎙️ Ses/seslendirme stratejisi
    - 📅 Akıllı zamanlama
    - 📊 Analitik ve performans takibi
    
    ### Desteklenen Platformlar:
    - X (Twitter) - MVP
    - Instagram - Mimari hazır
    - TikTok - Mimari hazır
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    os.environ.get("FRONTEND_URL", "http://localhost:3000"),
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router)
app.include_router(workspace_router)
app.include_router(source_router)
app.include_router(story_router)
app.include_router(content_router)
app.include_router(schedule_router)
app.include_router(brand_router)
app.include_router(analytics_router)
# Admin & Integration routers
app.include_router(system_router)
app.include_router(integration_router)
app.include_router(ai_provider_router)
app.include_router(oauth_router)

@app.get("/api/health")
async def health_check():
    """Sistem sağlık kontrolü"""
    return {
        "status": "healthy",
        "service": "SignalForge AI News Engine",
        "version": "1.0.0"
    }

@app.get("/api/stats")
async def get_stats():
    """Veritabanı istatistikleri"""
    stats = await get_database_stats()
    return stats

@app.get("/api/")
async def root():
    """API ana sayfa"""
    return {
        "message": "SignalForge AI News Engine'e hoş geldiniz!",
        "docs": "/docs",
        "health": "/api/health",
        "version": "1.0.0",
        "endpoints": {
            "auth": "/api/auth",
            "workspaces": "/api/workspaces",
            "sources": "/api/sources",
            "stories": "/api/stories",
            "content": "/api/content",
            "schedule": "/api/schedule",
            "brands": "/api/brands",
            "analytics": "/api/analytics",
            "admin": {
                "system": "/api/admin/system",
                "integrations": "/api/admin/integrations",
                "ai_providers": "/api/admin/ai-providers"
            },
            "oauth": "/api/oauth"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
