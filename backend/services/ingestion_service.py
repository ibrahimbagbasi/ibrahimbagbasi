"""SignalForge - Source Ingestion Service"""
import asyncio
import hashlib
import re
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import feedparser
import aiohttp
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup

from database import sources_collection, ingested_items_collection
from models import (
    Source, SourceCreate, SourceType, IngestedItem, ItemStatus,
    NamedEntity, ContentCategory, generate_uuid
)


class SourceService:
    @staticmethod
    async def create_source(source_data: SourceCreate) -> Source:
        """Yeni kaynak oluştur"""
        source = Source(
            id=generate_uuid(),
            workspace_id=source_data.workspace_id,
            name=source_data.name,
            source_type=source_data.source_type,
            url=source_data.url,
            description=source_data.description,
            language=source_data.language,
            region=source_data.region,
            categories=source_data.categories,
            trust_score=source_data.trust_score,
            is_active=source_data.is_active,
            fetch_interval_minutes=source_data.fetch_interval_minutes,
            keywords=source_data.keywords,
            exclude_keywords=source_data.exclude_keywords
        )
        await sources_collection.insert_one(source.model_dump())
        return source
    
    @staticmethod
    async def get_source(source_id: str) -> Optional[Source]:
        """Kaynak getir"""
        doc = await sources_collection.find_one({"id": source_id})
        return Source(**doc) if doc else None
    
    @staticmethod
    async def get_workspace_sources(workspace_id: str, active_only: bool = False) -> List[Source]:
        """Çalışma alanı kaynaklarını getir"""
        query = {"workspace_id": workspace_id}
        if active_only:
            query["is_active"] = True
        docs = await sources_collection.find(query).to_list(500)
        return [Source(**d) for d in docs]
    
    @staticmethod
    async def update_source(source_id: str, update_data: dict) -> Optional[Source]:
        """Kaynak güncelle"""
        update_data["updated_at"] = datetime.utcnow()
        await sources_collection.update_one(
            {"id": source_id},
            {"$set": update_data}
        )
        return await SourceService.get_source(source_id)
    
    @staticmethod
    async def delete_source(source_id: str) -> bool:
        """Kaynak sil"""
        result = await sources_collection.delete_one({"id": source_id})
        return result.deleted_count > 0
    
    @staticmethod
    async def get_sources_to_fetch() -> List[Source]:
        """Fetch edilecek kaynakları getir"""
        now = datetime.utcnow()
        docs = await sources_collection.find({
            "is_active": True,
            "$or": [
                {"last_fetched_at": None},
                {"last_fetched_at": {"$lt": now - timedelta(minutes=5)}}
            ]
        }).to_list(100)
        return [Source(**d) for d in docs]


class IngestionService:
    """Kaynak içerik toplama servisi"""
    
    GOOGLE_NEWS_RSS_BASE = "https://news.google.com/rss/search?q={query}&hl={lang}&gl={region}&ceid={region}:{lang}"
    
    @staticmethod
    def generate_content_hash(content: str) -> str:
        """İçerik hash'i oluştur"""
        normalized = re.sub(r'\s+', ' ', content.lower().strip())
        return hashlib.sha256(normalized.encode()).hexdigest()[:32]
    
    @staticmethod
    def extract_canonical_url(url: str) -> str:
        """Canonical URL çıkar"""
        parsed = urlparse(url)
        # Remove tracking parameters
        clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        return clean_url.rstrip('/')
    
    @staticmethod
    def detect_category(text: str, keywords: List[str]) -> ContentCategory:
        """Kategori tespit et"""
        text_lower = text.lower()
        
        category_keywords = {
            ContentCategory.POLITICS: ['siyaset', 'politika', 'seçim', 'meclis', 'hükümet', 'bakan', 'parti', 'oy'],
            ContentCategory.WORLD: ['dünya', 'uluslararası', 'global', 'abd', 'avrupa', 'rusya', 'çin'],
            ContentCategory.TECH: ['teknoloji', 'yazılım', 'uygulama', 'yapay zeka', 'ai', 'dijital', 'siber'],
            ContentCategory.FINANCE: ['ekonomi', 'finans', 'borsa', 'dolar', 'euro', 'enflasyon', 'faiz', 'piyasa'],
            ContentCategory.SPORTS: ['spor', 'futbol', 'basketbol', 'maç', 'şampiyon', 'lig', 'takım'],
            ContentCategory.ENTERTAINMENT: ['eğlence', 'dizi', 'film', 'sanat', 'müzik', 'ünlü', 'magazin'],
            ContentCategory.HEALTH: ['sağlık', 'hastane', 'doktor', 'hastalık', 'tedavi', 'aşı', 'tıp'],
            ContentCategory.SCIENCE: ['bilim', 'araştırma', 'keşif', 'uzay', 'nasa', 'deney'],
            ContentCategory.BUSINESS: ['iş', 'şirket', 'yatırım', 'girişim', 'startup', 'ceo'],
            ContentCategory.LOCAL: ['yerel', 'şehir', 'il', 'belediye', 'valilik', 'mahalle']
        }
        
        scores = {}
        for cat, kws in category_keywords.items():
            score = sum(1 for kw in kws if kw in text_lower)
            if score > 0:
                scores[cat] = score
        
        if scores:
            return max(scores, key=scores.get)
        return ContentCategory.OTHER
    
    @staticmethod
    def extract_basic_entities(text: str) -> List[NamedEntity]:
        """Basit entity çıkarma"""
        entities = []
        # Simple pattern matching for Turkish names and organizations
        # In production, use a proper NER model
        
        # Look for capitalized word sequences (potential names)
        name_pattern = r'\b([A-ZİÖÜŞĞÇ][a-zıöüşğç]+(?:\s+[A-ZİÖÜŞĞÇ][a-zıöüşğç]+)+)\b'
        matches = re.findall(name_pattern, text)
        for match in matches[:10]:  # Limit to 10
            entities.append(NamedEntity(text=match, type="PERSON", confidence=0.6))
        
        return entities
    
    @staticmethod
    async def fetch_rss_feed(source: Source) -> List[Dict[str, Any]]:
        """RSS feed'den içerik topla"""
        items = []
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(source.url, timeout=30) as response:
                    if response.status == 200:
                        content = await response.text()
                        feed = feedparser.parse(content)
                        
                        for entry in feed.entries[:50]:  # Limit per fetch
                            item = {
                                "title": entry.get("title", ""),
                                "link": entry.get("link", ""),
                                "summary": entry.get("summary", entry.get("description", "")),
                                "published": entry.get("published_parsed"),
                                "author": entry.get("author", "")
                            }
                            items.append(item)
        except Exception as e:
            print(f"RSS fetch error for {source.name}: {e}")
            await sources_collection.update_one(
                {"id": source.id},
                {"$set": {"last_error": str(e), "fetch_error_count": source.fetch_error_count + 1}}
            )
        
        return items
    
    @staticmethod
    async def fetch_google_news(source: Source) -> List[Dict[str, Any]]:
        """Google News RSS'den içerik topla"""
        items = []
        try:
            # Build Google News RSS URL
            query = "+".join(source.keywords) if source.keywords else "haberler"
            url = IngestionService.GOOGLE_NEWS_RSS_BASE.format(
                query=query,
                lang=source.language,
                region=source.region
            )
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as response:
                    if response.status == 200:
                        content = await response.text()
                        feed = feedparser.parse(content)
                        
                        for entry in feed.entries[:30]:
                            # Clean Google News redirect URL
                            link = entry.get("link", "")
                            
                            item = {
                                "title": entry.get("title", ""),
                                "link": link,
                                "summary": entry.get("summary", ""),
                                "published": entry.get("published_parsed"),
                                "author": entry.get("source", {}).get("title", "Google News")
                            }
                            items.append(item)
        except Exception as e:
            print(f"Google News fetch error: {e}")
        
        return items
    
    @staticmethod
    async def process_source(source: Source, workspace_id: str) -> int:
        """Kaynak içeriklerini işle"""
        items = []
        
        if source.source_type == SourceType.RSS:
            items = await IngestionService.fetch_rss_feed(source)
        elif source.source_type == SourceType.GOOGLE_NEWS:
            items = await IngestionService.fetch_google_news(source)
        
        processed_count = 0
        for item in items:
            try:
                # Generate content hash for deduplication
                content_text = f"{item.get('title', '')} {item.get('summary', '')}"
                content_hash = IngestionService.generate_content_hash(content_text)
                
                # Check for duplicates
                existing = await ingested_items_collection.find_one({
                    "workspace_id": workspace_id,
                    "$or": [
                        {"content_hash": content_hash},
                        {"canonical_url": IngestionService.extract_canonical_url(item.get("link", ""))}
                    ]
                })
                
                if existing:
                    continue
                
                # Check exclude keywords
                if source.exclude_keywords:
                    skip = False
                    for kw in source.exclude_keywords:
                        if kw.lower() in content_text.lower():
                            skip = True
                            break
                    if skip:
                        continue
                
                # Detect category
                category = IngestionService.detect_category(
                    content_text, source.keywords
                )
                
                # Extract entities
                entities = IngestionService.extract_basic_entities(content_text)
                
                # Parse published date
                published_at = None
                if item.get("published"):
                    try:
                        from time import mktime
                        published_at = datetime.fromtimestamp(mktime(item["published"]))
                    except Exception:
                        pass
                
                ingested_item = IngestedItem(
                    id=generate_uuid(),
                    workspace_id=workspace_id,
                    source_id=source.id,
                    source_name=source.name,
                    source_type=source.source_type,
                    source_url=source.url,
                    canonical_url=IngestionService.extract_canonical_url(item.get("link", "")),
                    title=item.get("title", "")[:500],
                    excerpt=item.get("summary", "")[:1000] if item.get("summary") else None,
                    author=item.get("author", ""),
                    published_at=published_at,
                    language=source.language,
                    region=source.region,
                    category=category,
                    keywords=source.keywords,
                    named_entities=entities,
                    source_trust_score=source.trust_score,
                    content_hash=content_hash,
                    status=ItemStatus.NEW
                )
                
                await ingested_items_collection.insert_one(ingested_item.model_dump())
                processed_count += 1
                
            except Exception as e:
                print(f"Error processing item: {e}")
                continue
        
        # Update source fetch stats
        await sources_collection.update_one(
            {"id": source.id},
            {
                "$set": {
                    "last_fetched_at": datetime.utcnow(),
                    "last_error": None
                },
                "$inc": {"items_fetched_total": processed_count}
            }
        )
        
        return processed_count
    
    @staticmethod
    async def get_ingested_items(
        workspace_id: str,
        status: Optional[ItemStatus] = None,
        limit: int = 50,
        skip: int = 0
    ) -> List[IngestedItem]:
        """Toplanan içerikleri getir"""
        query = {"workspace_id": workspace_id}
        if status:
            query["status"] = status.value
        
        docs = await ingested_items_collection.find(query).sort(
            "discovered_at", -1
        ).skip(skip).limit(limit).to_list(limit)
        
        return [IngestedItem(**d) for d in docs]
    
    @staticmethod
    async def run_ingestion_cycle(workspace_id: str) -> Dict[str, int]:
        """Tam bir ingestion döngüsü çalıştır"""
        sources = await SourceService.get_workspace_sources(workspace_id, active_only=True)
        
        results = {"sources_processed": 0, "items_ingested": 0}
        
        for source in sources:
            count = await IngestionService.process_source(source, workspace_id)
            results["sources_processed"] += 1
            results["items_ingested"] += count
        
        return results
