"""SignalForge AI News Engine - Database Connection"""
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "signalforge")

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

def get_db():
    """Get database instance"""
    return db

# Collections
users_collection = db["users"]
workspaces_collection = db["workspaces"]
workspace_members_collection = db["workspace_members"]
brands_collection = db["brands"]
connected_accounts_collection = db["connected_accounts"]
sources_collection = db["sources"]
ingested_items_collection = db["ingested_items"]
story_clusters_collection = db["story_clusters"]
verification_records_collection = db["verification_records"]
evidence_packets_collection = db["evidence_packets"]
generated_posts_collection = db["generated_posts"]
generated_assets_collection = db["generated_assets"]
generated_audio_collection = db["generated_audio"]
subtitle_scripts_collection = db["subtitle_scripts"]
schedules_collection = db["schedules"]
publish_logs_collection = db["publish_logs"]
analytics_snapshots_collection = db["analytics_snapshots"]
ab_tests_collection = db["ab_tests"]
safety_flags_collection = db["safety_flags"]
brand_presets_collection = db["brand_presets"]
model_prompts_collection = db["model_prompts"]
review_actions_collection = db["review_actions"]
system_settings_collection = db["system_settings"]
# New collections for self-hosted architecture
platform_integrations_collection = db["platform_integrations"]
ai_providers_collection = db["ai_providers"]
ai_provider_mappings_collection = db["ai_provider_mappings"]
provider_usage_logs_collection = db["provider_usage_logs"]

async def init_indexes():
    """Create database indexes for optimal performance"""
    # Users indexes
    await users_collection.create_index("email", unique=True)
    await users_collection.create_index("id", unique=True)
    
    # Workspaces indexes
    await workspaces_collection.create_index("id", unique=True)
    await workspaces_collection.create_index("owner_id")
    
    # Workspace members indexes
    await workspace_members_collection.create_index("id", unique=True)
    await workspace_members_collection.create_index([("workspace_id", 1), ("user_id", 1)], unique=True)
    
    # Brands indexes
    await brands_collection.create_index("id", unique=True)
    await brands_collection.create_index("workspace_id")
    
    # Connected accounts indexes
    await connected_accounts_collection.create_index("id", unique=True)
    await connected_accounts_collection.create_index("brand_id")
    await connected_accounts_collection.create_index("platform")
    
    # Sources indexes
    await sources_collection.create_index("id", unique=True)
    await sources_collection.create_index("workspace_id")
    await sources_collection.create_index("source_type")
    await sources_collection.create_index("is_active")
    
    # Ingested items indexes
    await ingested_items_collection.create_index("id", unique=True)
    await ingested_items_collection.create_index("content_hash")
    await ingested_items_collection.create_index("canonical_url")
    await ingested_items_collection.create_index([("workspace_id", 1), ("discovered_at", -1)])
    await ingested_items_collection.create_index("cluster_id")
    await ingested_items_collection.create_index("status")
    
    # Story clusters indexes
    await story_clusters_collection.create_index("id", unique=True)
    await story_clusters_collection.create_index([("workspace_id", 1), ("created_at", -1)])
    await story_clusters_collection.create_index("status")
    await story_clusters_collection.create_index("trend_score")
    
    # Verification records indexes
    await verification_records_collection.create_index("id", unique=True)
    await verification_records_collection.create_index("cluster_id")
    
    # Generated posts indexes
    await generated_posts_collection.create_index("id", unique=True)
    await generated_posts_collection.create_index([("cluster_id", 1), ("platform", 1)])
    await generated_posts_collection.create_index("status")
    await generated_posts_collection.create_index("scheduled_at")
    
    # Generated assets indexes
    await generated_assets_collection.create_index("id", unique=True)
    await generated_assets_collection.create_index("post_id")
    await generated_assets_collection.create_index("cluster_id")
    
    # Schedules indexes
    await schedules_collection.create_index("id", unique=True)
    await schedules_collection.create_index([("scheduled_at", 1), ("status", 1)])
    await schedules_collection.create_index("account_id")
    
    # Publish logs indexes
    await publish_logs_collection.create_index("id", unique=True)
    await publish_logs_collection.create_index([("account_id", 1), ("published_at", -1)])
    await publish_logs_collection.create_index("post_id")
    
    # Analytics snapshots indexes
    await analytics_snapshots_collection.create_index("id", unique=True)
    await analytics_snapshots_collection.create_index([("post_id", 1), ("captured_at", -1)])
    
    # New indexes for self-hosted architecture
    await platform_integrations_collection.create_index("id", unique=True)
    await platform_integrations_collection.create_index([("platform_type", 1), ("scope", 1), ("scope_id", 1)])
    await platform_integrations_collection.create_index("is_active")
    
    await ai_providers_collection.create_index("id", unique=True)
    await ai_providers_collection.create_index([("provider_type", 1), ("is_active", 1)])
    await ai_providers_collection.create_index([("scope", 1), ("scope_id", 1)])
    
    await ai_provider_mappings_collection.create_index("id", unique=True)
    await ai_provider_mappings_collection.create_index([("task_type", 1), ("scope", 1)])
    
    await provider_usage_logs_collection.create_index([("provider_id", 1), ("created_at", -1)])
    await provider_usage_logs_collection.create_index("task_type")
    
    print("✅ Database indexes created successfully")

async def get_database_stats():
    """Get database statistics"""
    stats = {
        "users": await users_collection.count_documents({}),
        "workspaces": await workspaces_collection.count_documents({}),
        "brands": await brands_collection.count_documents({}),
        "connected_accounts": await connected_accounts_collection.count_documents({}),
        "sources": await sources_collection.count_documents({}),
        "ingested_items": await ingested_items_collection.count_documents({}),
        "story_clusters": await story_clusters_collection.count_documents({}),
        "generated_posts": await generated_posts_collection.count_documents({}),
        "schedules": await schedules_collection.count_documents({}),
        "publish_logs": await publish_logs_collection.count_documents({}),
        "platform_integrations": await platform_integrations_collection.count_documents({}),
        "ai_providers": await ai_providers_collection.count_documents({})
    }
    return stats
