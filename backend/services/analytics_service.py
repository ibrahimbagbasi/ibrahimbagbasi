"""SignalForge - Analytics Service"""
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from collections import defaultdict

from database import (
    analytics_snapshots_collection, publish_logs_collection,
    generated_posts_collection, story_clusters_collection,
    connected_accounts_collection, sources_collection,
    ingested_items_collection
)
from models import (
    AnalyticsSnapshot, Platform, generate_uuid
)


class AnalyticsService:
    """Analitik servisi"""
    
    @staticmethod
    async def record_analytics_snapshot(
        post_id: str,
        account_id: str,
        workspace_id: str,
        platform: Platform,
        metrics: Dict[str, Any]
    ) -> AnalyticsSnapshot:
        """Analitik snapshot kaydet"""
        snapshot = AnalyticsSnapshot(
            id=generate_uuid(),
            post_id=post_id,
            account_id=account_id,
            workspace_id=workspace_id,
            platform=platform,
            impressions=metrics.get("impressions", 0),
            reach=metrics.get("reach", 0),
            engagement_count=metrics.get("engagement_count", 0),
            engagement_rate=metrics.get("engagement_rate", 0.0),
            likes=metrics.get("likes", 0),
            comments=metrics.get("comments", 0),
            shares=metrics.get("shares", 0),
            saves=metrics.get("saves", 0),
            reposts=metrics.get("reposts", 0),
            clicks=metrics.get("clicks", 0),
            video_views=metrics.get("video_views", 0),
            watch_time_seconds=metrics.get("watch_time_seconds", 0.0),
            completion_rate=metrics.get("completion_rate", 0.0),
            follower_change=metrics.get("follower_change", 0),
            raw_data=metrics
        )
        
        await analytics_snapshots_collection.insert_one(snapshot.model_dump())
        return snapshot
    
    @staticmethod
    async def get_post_analytics(
        post_id: str,
        limit: int = 10
    ) -> List[AnalyticsSnapshot]:
        """Post analitiklerini getir"""
        docs = await analytics_snapshots_collection.find(
            {"post_id": post_id}
        ).sort("captured_at", -1).limit(limit).to_list(limit)
        
        return [AnalyticsSnapshot(**d) for d in docs]
    
    @staticmethod
    async def get_workspace_dashboard(
        workspace_id: str,
        days: int = 7
    ) -> Dict[str, Any]:
        """Workspace dashboard verilerini getir"""
        since = datetime.utcnow() - timedelta(days=days)
        
        # Count sources
        sources_count = await sources_collection.count_documents({
            "workspace_id": workspace_id,
            "is_active": True
        })
        
        # Count ingested items
        items_count = await ingested_items_collection.count_documents({
            "workspace_id": workspace_id,
            "discovered_at": {"$gte": since}
        })
        
        # Count clusters
        clusters_count = await story_clusters_collection.count_documents({
            "workspace_id": workspace_id,
            "created_at": {"$gte": since}
        })
        
        # Count generated posts
        posts_count = await generated_posts_collection.count_documents({
            "workspace_id": workspace_id,
            "created_at": {"$gte": since}
        })
        
        # Count published posts
        published_count = await publish_logs_collection.count_documents({
            "workspace_id": workspace_id,
            "status": "success",
            "published_at": {"$gte": since}
        })
        
        # Count connected accounts
        accounts_count = await connected_accounts_collection.count_documents({
            "workspace_id": workspace_id,
            "is_active": True
        })
        
        # Get status distribution for clusters
        cluster_statuses = await story_clusters_collection.aggregate([
            {"$match": {"workspace_id": workspace_id, "created_at": {"$gte": since}}},
            {"$group": {"_id": "$status", "count": {"$sum": 1}}}
        ]).to_list(20)
        
        # Get category distribution
        category_dist = await story_clusters_collection.aggregate([
            {"$match": {"workspace_id": workspace_id, "created_at": {"$gte": since}}},
            {"$group": {"_id": "$main_category", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]).to_list(10)
        
        return {
            "period_days": days,
            "sources_active": sources_count,
            "items_ingested": items_count,
            "clusters_created": clusters_count,
            "posts_generated": posts_count,
            "posts_published": published_count,
            "accounts_active": accounts_count,
            "cluster_statuses": {s["_id"]: s["count"] for s in cluster_statuses},
            "category_distribution": {c["_id"]: c["count"] for c in category_dist}
        }
    
    @staticmethod
    async def get_source_performance(
        workspace_id: str,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """Kaynak performansını getir"""
        since = datetime.utcnow() - timedelta(days=days)
        
        pipeline = [
            {"$match": {
                "workspace_id": workspace_id,
                "discovered_at": {"$gte": since}
            }},
            {"$group": {
                "_id": "$source_id",
                "source_name": {"$first": "$source_name"},
                "items_count": {"$sum": 1},
                "avg_trust": {"$avg": "$source_trust_score"}
            }},
            {"$sort": {"items_count": -1}},
            {"$limit": 20}
        ]
        
        results = await ingested_items_collection.aggregate(pipeline).to_list(20)
        return results
    
    @staticmethod
    async def get_posting_performance(
        workspace_id: str,
        account_id: Optional[str] = None,
        days: int = 30
    ) -> Dict[str, Any]:
        """Yayın performansını getir"""
        since = datetime.utcnow() - timedelta(days=days)
        
        match = {
            "workspace_id": workspace_id,
            "published_at": {"$gte": since}
        }
        if account_id:
            match["account_id"] = account_id
        
        # Get success rate
        total = await publish_logs_collection.count_documents(match)
        success = await publish_logs_collection.count_documents({**match, "status": "success"})
        failed = await publish_logs_collection.count_documents({**match, "status": "failed"})
        
        # Get daily distribution
        daily_pipeline = [
            {"$match": match},
            {"$group": {
                "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$published_at"}},
                "count": {"$sum": 1},
                "success": {"$sum": {"$cond": [{"$eq": ["$status", "success"]}, 1, 0]}}
            }},
            {"$sort": {"_id": 1}}
        ]
        
        daily_stats = await publish_logs_collection.aggregate(daily_pipeline).to_list(60)
        
        return {
            "total_posts": total,
            "successful": success,
            "failed": failed,
            "success_rate": (success / total * 100) if total > 0 else 0,
            "daily_distribution": daily_stats
        }
    
    @staticmethod
    async def get_top_performing_content(
        workspace_id: str,
        metric: str = "engagement_rate",
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """En iyi performans gösteren içerikleri getir"""
        # Get latest analytics for each post
        pipeline = [
            {"$match": {"workspace_id": workspace_id}},
            {"$sort": {"captured_at": -1}},
            {"$group": {
                "_id": "$post_id",
                "latest": {"$first": "$$ROOT"}
            }},
            {"$replaceRoot": {"newRoot": "$latest"}},
            {"$sort": {metric: -1}},
            {"$limit": limit}
        ]
        
        results = await analytics_snapshots_collection.aggregate(pipeline).to_list(limit)
        
        # Enrich with post data
        enriched = []
        for r in results:
            post_doc = await generated_posts_collection.find_one({"id": r["post_id"]})
            if post_doc:
                enriched.append({
                    "analytics": r,
                    "post": {
                        "id": post_doc["id"],
                        "main_text": post_doc.get("main_text", "")[:100],
                        "platform": post_doc.get("platform"),
                        "published_at": post_doc.get("published_at")
                    }
                })
        
        return enriched
    
    @staticmethod
    async def get_trend_analysis(
        workspace_id: str,
        days: int = 7
    ) -> Dict[str, Any]:
        """Trend analizi yap"""
        since = datetime.utcnow() - timedelta(days=days)
        
        # Get top keywords from recent clusters
        keyword_pipeline = [
            {"$match": {
                "workspace_id": workspace_id,
                "created_at": {"$gte": since}
            }},
            {"$unwind": "$keywords"},
            {"$group": {
                "_id": "$keywords",
                "count": {"$sum": 1},
                "avg_trend_score": {"$avg": "$trend_score"}
            }},
            {"$sort": {"count": -1}},
            {"$limit": 20}
        ]
        
        top_keywords = await story_clusters_collection.aggregate(keyword_pipeline).to_list(20)
        
        # Get category trends
        category_pipeline = [
            {"$match": {
                "workspace_id": workspace_id,
                "created_at": {"$gte": since}
            }},
            {"$group": {
                "_id": "$main_category",
                "count": {"$sum": 1},
                "avg_trend_score": {"$avg": "$trend_score"},
                "avg_trust_score": {"$avg": "$trust_score"}
            }},
            {"$sort": {"avg_trend_score": -1}}
        ]
        
        category_trends = await story_clusters_collection.aggregate(category_pipeline).to_list(20)
        
        return {
            "period_days": days,
            "top_keywords": top_keywords,
            "category_trends": category_trends
        }
