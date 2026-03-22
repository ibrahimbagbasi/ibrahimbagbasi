"""SignalForge - Story Clustering & Verification Service"""
import re
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from collections import defaultdict

from database import (
    ingested_items_collection, story_clusters_collection,
    verification_records_collection, evidence_packets_collection
)
from models import (
    IngestedItem, StoryCluster, ClusterScores, ItemStatus,
    VerificationRecord, EvidencePacket, VerificationStatus,
    RiskLevel, ContentCategory, NamedEntity, generate_uuid
)


class ClusteringService:
    """Haber kümeleme servisi"""
    
    # Risk categories that need stricter review
    HIGH_RISK_CATEGORIES = [
        ContentCategory.POLITICS,
        ContentCategory.HEALTH,
    ]
    
    # Keywords that trigger risk flags
    RISK_KEYWORDS = {
        'crisis': ['kriz', 'acil', 'alarm', 'tehlike', 'felaket'],
        'violence': ['şiddet', 'saldırı', 'terör', 'patlama', 'silah'],
        'political': ['seçim', 'oy', 'parti', 'siyasi', 'muhalefet'],
        'health': ['salgın', 'virüs', 'hastalık', 'ölüm', 'ölüm'],
        'legal': ['dava', 'mahkeme', 'tutuklama', 'suç', 'ceza'],
        'financial_crisis': ['iflas', 'kriz', 'çöküş', 'batma']
    }
    
    @staticmethod
    def calculate_similarity(item1: IngestedItem, item2: IngestedItem) -> float:
        """Basit benzerlik hesapla"""
        # Simple word overlap similarity
        words1 = set(item1.title.lower().split())
        words2 = set(item2.title.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        jaccard = len(intersection) / len(union) if union else 0
        
        # Boost if same category
        category_boost = 0.2 if item1.category == item2.category else 0
        
        # Boost if similar entities
        entity_names1 = {e.text.lower() for e in item1.named_entities}
        entity_names2 = {e.text.lower() for e in item2.named_entities}
        entity_overlap = len(entity_names1.intersection(entity_names2))
        entity_boost = min(0.3, entity_overlap * 0.1)
        
        return min(1.0, jaccard + category_boost + entity_boost)
    
    @staticmethod
    def detect_risk_level(text: str, category: ContentCategory) -> RiskLevel:
        """Risk seviyesi tespit et"""
        text_lower = text.lower()
        risk_score = 0
        
        # Check category risk
        if category in ClusteringService.HIGH_RISK_CATEGORIES:
            risk_score += 2
        
        # Check risk keywords
        for risk_type, keywords in ClusteringService.RISK_KEYWORDS.items():
            for kw in keywords:
                if kw in text_lower:
                    risk_score += 1
                    break
        
        if risk_score >= 4:
            return RiskLevel.CRITICAL
        elif risk_score >= 3:
            return RiskLevel.HIGH
        elif risk_score >= 2:
            return RiskLevel.MEDIUM
        return RiskLevel.LOW
    
    @staticmethod
    async def cluster_new_items(workspace_id: str) -> Dict[str, int]:
        """Yeni içerikleri kümele"""
        # Get unclustered items
        items_docs = await ingested_items_collection.find({
            "workspace_id": workspace_id,
            "status": ItemStatus.NEW.value,
            "cluster_id": None
        }).sort("discovered_at", -1).to_list(200)
        
        items = [IngestedItem(**d) for d in items_docs]
        
        if not items:
            return {"clusters_created": 0, "items_clustered": 0}
        
        # Get recent clusters to potentially add to
        recent_clusters_docs = await story_clusters_collection.find({
            "workspace_id": workspace_id,
            "created_at": {"$gte": datetime.utcnow() - timedelta(hours=24)},
            "status": {"$in": [ItemStatus.NEW.value, ItemStatus.CLUSTERED.value, ItemStatus.VERIFIED.value]}
        }).to_list(100)
        
        recent_clusters = [StoryCluster(**d) for d in recent_clusters_docs]
        
        clusters_created = 0
        items_clustered = 0
        processed_items = set()
        
        for item in items:
            if item.id in processed_items:
                continue
            
            # Try to find matching cluster
            best_cluster = None
            best_score = 0.5  # Minimum similarity threshold
            
            for cluster in recent_clusters:
                # Get primary item of cluster
                if cluster.primary_item_id:
                    primary_doc = await ingested_items_collection.find_one({"id": cluster.primary_item_id})
                    if primary_doc:
                        primary_item = IngestedItem(**primary_doc)
                        similarity = ClusteringService.calculate_similarity(item, primary_item)
                        if similarity > best_score:
                            best_score = similarity
                            best_cluster = cluster
            
            if best_cluster:
                # Add to existing cluster
                await ingested_items_collection.update_one(
                    {"id": item.id},
                    {"$set": {"cluster_id": best_cluster.id, "status": ItemStatus.CLUSTERED.value}}
                )
                await story_clusters_collection.update_one(
                    {"id": best_cluster.id},
                    {
                        "$push": {"item_ids": item.id},
                        "$inc": {"item_count": 1},
                        "$set": {"last_updated_at": datetime.utcnow()}
                    }
                )
                items_clustered += 1
                processed_items.add(item.id)
            else:
                # Create new cluster
                combined_text = f"{item.title} {item.excerpt or ''}"
                risk_level = ClusteringService.detect_risk_level(combined_text, item.category)
                
                cluster = StoryCluster(
                    id=generate_uuid(),
                    workspace_id=workspace_id,
                    title=item.title,
                    summary=item.excerpt,
                    main_category=item.category or ContentCategory.OTHER,
                    keywords=item.keywords,
                    named_entities=item.named_entities,
                    language=item.language,
                    region=item.region,
                    item_ids=[item.id],
                    item_count=1,
                    primary_item_id=item.id,
                    scores=ClusterScores(
                        freshness=1.0,
                        source_quality=item.source_trust_score,
                        cross_source_count=1
                    ),
                    trend_score=0.5,
                    trust_score=item.source_trust_score,
                    risk_level=risk_level,
                    verification_status=VerificationStatus.PENDING
                )
                
                await story_clusters_collection.insert_one(cluster.model_dump())
                await ingested_items_collection.update_one(
                    {"id": item.id},
                    {"$set": {"cluster_id": cluster.id, "status": ItemStatus.CLUSTERED.value}}
                )
                
                recent_clusters.append(cluster)
                clusters_created += 1
                items_clustered += 1
                processed_items.add(item.id)
        
        return {"clusters_created": clusters_created, "items_clustered": items_clustered}
    
    @staticmethod
    async def get_clusters(
        workspace_id: str,
        status: Optional[ItemStatus] = None,
        verification_status: Optional[VerificationStatus] = None,
        limit: int = 50,
        skip: int = 0
    ) -> List[StoryCluster]:
        """Kümeleri getir"""
        query = {"workspace_id": workspace_id}
        if status:
            query["status"] = status.value
        if verification_status:
            query["verification_status"] = verification_status.value
        
        docs = await story_clusters_collection.find(query).sort(
            "created_at", -1
        ).skip(skip).limit(limit).to_list(limit)
        
        return [StoryCluster(**d) for d in docs]
    
    @staticmethod
    async def get_cluster(cluster_id: str) -> Optional[StoryCluster]:
        """Küme getir"""
        doc = await story_clusters_collection.find_one({"id": cluster_id})
        return StoryCluster(**doc) if doc else None


class VerificationService:
    """Haber doğrulama servisi"""
    
    @staticmethod
    async def verify_cluster(cluster_id: str) -> VerificationRecord:
        """Küme doğrulaması yap"""
        cluster = await ClusteringService.get_cluster(cluster_id)
        if not cluster:
            raise ValueError("Küme bulunamadı")
        
        # Get all items in cluster
        items_docs = await ingested_items_collection.find(
            {"cluster_id": cluster_id}
        ).to_list(100)
        items = [IngestedItem(**d) for d in items_docs]
        
        # Calculate verification metrics
        unique_sources = set(item.source_name for item in items)
        source_count = len(unique_sources)
        
        # Calculate average trust score
        avg_trust = sum(item.source_trust_score for item in items) / len(items) if items else 0
        
        # Determine verification status
        is_hard_news = cluster.main_category in [
            ContentCategory.POLITICS, ContentCategory.WORLD, 
            ContentCategory.HEALTH, ContentCategory.FINANCE
        ]
        
        risk_flags = []
        if cluster.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            risk_flags.append("Yüksek risk kategorisi")
        
        # Build evidence packet
        evidence = EvidencePacket(
            id=generate_uuid(),
            cluster_id=cluster_id,
            source_list=[{"name": item.source_name, "url": item.canonical_url} for item in items],
            timestamps=[item.discovered_at for item in items if item.discovered_at],
            confidence_score=avg_trust,
            risk_notes=risk_flags
        )
        await evidence_packets_collection.insert_one(evidence.model_dump())
        
        # Determine verification status based on rules
        requires_manual = False
        auto_publish = False
        status = VerificationStatus.PENDING
        
        if is_hard_news:
            if source_count >= 2 and avg_trust >= 0.7:
                status = VerificationStatus.VERIFIED
                auto_publish = cluster.risk_level == RiskLevel.LOW
            elif source_count == 1:
                status = VerificationStatus.MANUAL_REVIEW
                requires_manual = True
                risk_flags.append("Sert haber - tek kaynak")
            else:
                status = VerificationStatus.UNVERIFIED
        else:
            # Soft news - more lenient
            if avg_trust >= 0.6:
                status = VerificationStatus.VERIFIED
                auto_publish = cluster.risk_level == RiskLevel.LOW
            else:
                status = VerificationStatus.MANUAL_REVIEW
                requires_manual = True
        
        # High risk always needs review
        if cluster.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            requires_manual = True
            auto_publish = False
            if status == VerificationStatus.VERIFIED:
                status = VerificationStatus.MANUAL_REVIEW
        
        # Create verification record
        record = VerificationRecord(
            id=generate_uuid(),
            cluster_id=cluster_id,
            status=status,
            independent_source_count=source_count,
            reputable_source_count=sum(1 for item in items if item.source_trust_score >= 0.7),
            evidence_packet_id=evidence.id,
            risk_flags=risk_flags,
            is_hard_news=is_hard_news,
            requires_manual_review=requires_manual,
            auto_publish_allowed=auto_publish,
            verified_at=datetime.utcnow() if status == VerificationStatus.VERIFIED else None
        )
        await verification_records_collection.insert_one(record.model_dump())
        
        # Update cluster
        new_status = ItemStatus.VERIFIED if status == VerificationStatus.VERIFIED else ItemStatus.CLUSTERED
        await story_clusters_collection.update_one(
            {"id": cluster_id},
            {
                "$set": {
                    "verification_status": status.value,
                    "status": new_status.value,
                    "trust_score": avg_trust,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        return record
    
    @staticmethod
    async def manual_review(
        cluster_id: str,
        reviewer_id: str,
        approved: bool,
        notes: Optional[str] = None
    ) -> VerificationRecord:
        """Manuel inceleme"""
        record_doc = await verification_records_collection.find_one({"cluster_id": cluster_id})
        if not record_doc:
            raise ValueError("Doğrulama kaydı bulunamadı")
        
        new_status = VerificationStatus.VERIFIED if approved else VerificationStatus.REJECTED
        
        await verification_records_collection.update_one(
            {"id": record_doc["id"]},
            {
                "$set": {
                    "status": new_status.value,
                    "reviewer_id": reviewer_id,
                    "reviewer_notes": notes,
                    "verified_at": datetime.utcnow(),
                    "auto_publish_allowed": approved
                }
            }
        )
        
        # Update cluster status
        cluster_status = ItemStatus.VERIFIED if approved else ItemStatus.REJECTED
        await story_clusters_collection.update_one(
            {"id": cluster_id},
            {
                "$set": {
                    "verification_status": new_status.value,
                    "status": cluster_status.value,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        updated_doc = await verification_records_collection.find_one({"id": record_doc["id"]})
        return VerificationRecord(**updated_doc)
    
    @staticmethod
    async def run_verification_cycle(workspace_id: str) -> Dict[str, int]:
        """Tüm bekleyen kümeleri doğrula"""
        clusters = await ClusteringService.get_clusters(
            workspace_id,
            verification_status=VerificationStatus.PENDING,
            limit=100
        )
        
        results = {"verified": 0, "manual_review": 0, "unverified": 0}
        
        for cluster in clusters:
            record = await VerificationService.verify_cluster(cluster.id)
            if record.status == VerificationStatus.VERIFIED:
                results["verified"] += 1
            elif record.status == VerificationStatus.MANUAL_REVIEW:
                results["manual_review"] += 1
            else:
                results["unverified"] += 1
        
        return results
