"""SignalForge - Sample Data Seeder"""
import asyncio
import sys
sys.path.insert(0, '/app/backend')

from datetime import datetime, timedelta
import random

from database import (
    users_collection, workspaces_collection, workspace_members_collection,
    brands_collection, connected_accounts_collection, sources_collection,
    ingested_items_collection, story_clusters_collection, verification_records_collection,
    generated_posts_collection, schedules_collection, publish_logs_collection,
    analytics_snapshots_collection
)
from models import (
    User, Workspace, WorkspaceMember, Brand, BrandVoice, ConnectedAccount,
    Source, IngestedItem, StoryCluster, ClusterScores, VerificationRecord,
    GeneratedPost, Schedule, PublishLog, AnalyticsSnapshot,
    UserRole, Platform, SourceType, ItemStatus, VerificationStatus,
    RiskLevel, ContentCategory, AutomationMode, PostingWindow, VisualStyle, VoiceStyle,
    generate_uuid
)
from auth import get_password_hash

# Sample Turkish news content
SAMPLE_NEWS = [
    {
        "title": "Türkiye'de yapay zeka yatırımları rekor seviyeye ulaştı",
        "summary": "2025 yılının ilk yarısında Türkiye'de yapay zeka alanına yapılan yatırımlar 500 milyon doları aştı.",
        "category": ContentCategory.TECH,
        "keywords": ["yapay zeka", "yatırım", "teknoloji", "startup"]
    },
    {
        "title": "İstanbul'da yeni metro hattı hizmete açıldı",
        "summary": "Kadıköy-Sultanbeyli metro hattı bugün itibariyle hizmete girdi. Hat, günde 500 bin yolcu taşıyacak.",
        "category": ContentCategory.LOCAL,
        "keywords": ["istanbul", "metro", "ulaşım", "toplu taşıma"]
    },
    {
        "title": "Merkez Bankası faiz kararını açıkladı",
        "summary": "TCMB, politika faizini sabit tutarak %45 seviyesinde bıraktı. Piyasalar kararı olumlu karşıladı.",
        "category": ContentCategory.FINANCE,
        "keywords": ["merkez bankası", "faiz", "ekonomi", "enflasyon"]
    },
    {
        "title": "Fenerbahçe Avrupa'da tarihi zafer elde etti",
        "summary": "Fenerbahçe, UEFA Avrupa Ligi'nde deplasmanda 3-0 galip gelerek çeyrek finale yükseldi.",
        "category": ContentCategory.SPORTS,
        "keywords": ["fenerbahçe", "avrupa ligi", "futbol", "zafer"]
    },
    {
        "title": "Türk bilim insanları kanser tedavisinde çığır açtı",
        "summary": "TÜBİTAK destekli araştırma ekibi, kanser hücrelerini hedefleyen yeni bir ilaç geliştirdi.",
        "category": ContentCategory.HEALTH,
        "keywords": ["kanser", "tedavi", "bilim", "tıp"]
    },
    {
        "title": "Elektrikli araç satışlarında patlama yaşanıyor",
        "summary": "Türkiye'de elektrikli araç satışları geçen yıla göre %200 arttı. Yerli üretim TOGG lider konumda.",
        "category": ContentCategory.TECH,
        "keywords": ["elektrikli araç", "togg", "otomotiv", "yeşil enerji"]
    },
    {
        "title": "Turizm sezonu erken açıldı: Oteller dolmaya başladı",
        "summary": "Antalya'da otellerin doluluk oranı Nisan ayında %80'i geçti. Alman ve İngiliz turistler öncülük ediyor.",
        "category": ContentCategory.BUSINESS,
        "keywords": ["turizm", "antalya", "otel", "tatil"]
    },
    {
        "title": "Yeni vergi düzenlemesi TBMM'de kabul edildi",
        "summary": "Dijital hizmet vergisi ile ilgili yeni düzenleme meclisten geçti. Büyük teknoloji şirketleri etkilenecek.",
        "category": ContentCategory.POLITICS,
        "keywords": ["vergi", "meclis", "dijital", "düzenleme"]
    },
    {
        "title": "İklim değişikliği: Türkiye'de kuraklık riski artıyor",
        "summary": "Meteoroloji uzmanları, önümüzdeki yıllarda Türkiye'de ciddi kuraklık riskleri öngörüyor.",
        "category": ContentCategory.SCIENCE,
        "keywords": ["iklim", "kuraklık", "çevre", "su"]
    },
    {
        "title": "Ünlü Türk dizisi Netflix'te dünya birincisi oldu",
        "summary": "Yapımcılığını Ay Yapım'ın üstlendiği dizi, 80 ülkede en çok izlenen yapım seçildi.",
        "category": ContentCategory.ENTERTAINMENT,
        "keywords": ["dizi", "netflix", "türk dizisi", "eğlence"]
    }
]

SAMPLE_SOURCES = [
    {"name": "TRT Haber", "type": SourceType.RSS, "url": "https://www.trthaber.com/sondakika.rss", "trust": 0.9},
    {"name": "Anadolu Ajansı", "type": SourceType.RSS, "url": "https://www.aa.com.tr/tr/rss/default.xml", "trust": 0.9},
    {"name": "Google News TR", "type": SourceType.GOOGLE_NEWS, "url": "https://news.google.com/rss?hl=tr&gl=TR&ceid=TR:tr", "trust": 0.8},
    {"name": "Teknoloji Haberleri", "type": SourceType.GOOGLE_NEWS, "url": "https://news.google.com/rss/search?q=teknoloji&hl=tr", "trust": 0.75},
    {"name": "Ekonomi Haberleri", "type": SourceType.GOOGLE_NEWS, "url": "https://news.google.com/rss/search?q=ekonomi&hl=tr", "trust": 0.8},
]

async def seed_data():
    print("🌱 SignalForge Sample Data Seeder")
    print("=" * 50)
    
    # Check if demo user exists
    demo_user = await users_collection.find_one({"email": "demo@signalforge.com"})
    
    if demo_user:
        print("✓ Demo user already exists, using existing data")
        user_id = demo_user["id"]
        workspace = await workspaces_collection.find_one({"owner_id": user_id})
        if workspace:
            workspace_id = workspace["id"]
        else:
            workspace_id = await create_workspace(user_id)
    else:
        # Create demo user
        user_id = generate_uuid()
        user = User(
            id=user_id,
            email="demo@signalforge.com",
            name="Demo Kullanıcı",
            language="tr",
            timezone="Europe/Istanbul",
            hashed_password=get_password_hash("Demo123456"),
            is_superadmin=True
        )
        await users_collection.insert_one(user.model_dump())
        print(f"✓ Demo user created: demo@signalforge.com / Demo123456")
        
        workspace_id = await create_workspace(user_id)
    
    # Create brands and accounts
    brand_id = await create_brand(workspace_id)
    account_id = await create_account(brand_id, workspace_id)
    
    # Create sources
    await create_sources(workspace_id)
    
    # Create sample stories and clusters
    cluster_ids = await create_stories_and_clusters(workspace_id)
    
    # Create generated posts
    post_ids = await create_posts(cluster_ids, account_id, workspace_id, brand_id)
    
    # Create schedules and publish logs
    await create_schedules_and_logs(post_ids, account_id, workspace_id)
    
    # Create analytics data
    await create_analytics(post_ids, account_id, workspace_id)
    
    print("=" * 50)
    print("✅ Sample data seeding complete!")
    print("\n📝 Login credentials:")
    print("   Email: demo@signalforge.com")
    print("   Password: Demo123456")

async def create_workspace(user_id):
    workspace_id = generate_uuid()
    workspace = Workspace(
        id=workspace_id,
        name="SignalForge Demo",
        description="Türkçe haber otomasyon demo çalışma alanı",
        default_language="tr",
        default_timezone="Europe/Istanbul",
        owner_id=user_id,
        settings={
            "automation_enabled": True,
            "default_risk_level": "low",
            "verification_required": True
        }
    )
    await workspaces_collection.insert_one(workspace.model_dump())
    
    member = WorkspaceMember(
        id=generate_uuid(),
        workspace_id=workspace_id,
        user_id=user_id,
        role=UserRole.ADMIN
    )
    await workspace_members_collection.insert_one(member.model_dump())
    print(f"✓ Workspace created: {workspace.name}")
    return workspace_id

async def create_brand(workspace_id):
    brand_id = generate_uuid()
    brand = Brand(
        id=brand_id,
        workspace_id=workspace_id,
        name="Teknoloji Haberleri TR",
        description="Türkiye'nin en güncel teknoloji haber kaynağı",
        niche="Teknoloji ve İnovasyon",
        target_audience="Teknoloji meraklıları, girişimciler, yazılımcılar",
        primary_language="tr",
        region="TR",
        voice=BrandVoice(
            tone="profesyonel",
            style="bilgilendirici",
            personality="güvenilir",
            banned_phrases=["clickbait", "şok", "inanılmaz"],
            preferred_phrases=["gelişme", "açıklama", "duyuru"]
        ),
        preferred_categories=[ContentCategory.TECH, ContentCategory.SCIENCE, ContentCategory.BUSINESS],
        keyword_targets=["yapay zeka", "teknoloji", "startup", "inovasyon"],
        image_style=VisualStyle.MODERN,
        voice_style=VoiceStyle.AUTHORITATIVE
    )
    await brands_collection.insert_one(brand.model_dump())
    print(f"✓ Brand created: {brand.name}")
    return brand_id

async def create_account(brand_id, workspace_id):
    account_id = generate_uuid()
    account = ConnectedAccount(
        id=account_id,
        brand_id=brand_id,
        workspace_id=workspace_id,
        platform=Platform.X,
        account_name="TeknoHaberTR",
        account_username="teknohabertr",
        niche="Teknoloji Haberleri",
        target_audience="Türk teknoloji meraklıları",
        country="TR",
        language="tr",
        timezone="Europe/Istanbul",
        automation_mode=AutomationMode.SEMI_AUTO,
        posting_frequency_max=10,
        posting_windows=[PostingWindow(start_hour=9, end_hour=22, days=[0,1,2,3,4,5,6])],
        quiet_hours_start=23,
        quiet_hours_end=7,
        risk_tolerance=RiskLevel.LOW,
        approved_categories=[ContentCategory.TECH, ContentCategory.SCIENCE],
        default_hashtag_count=3,
        thread_enabled=True,
        is_connected=True,
        connection_status="connected",
        access_token_encrypted="mock_token_demo"
    )
    await connected_accounts_collection.insert_one(account.model_dump())
    print(f"✓ Account created: @{account.account_username}")
    return account_id

async def create_sources(workspace_id):
    for src in SAMPLE_SOURCES:
        source = Source(
            id=generate_uuid(),
            workspace_id=workspace_id,
            name=src["name"],
            source_type=src["type"],
            url=src["url"],
            language="tr",
            region="TR",
            trust_score=src["trust"],
            is_active=True,
            fetch_interval_minutes=15,
            items_fetched_total=random.randint(50, 200),
            last_fetched_at=datetime.utcnow() - timedelta(minutes=random.randint(5, 60))
        )
        await sources_collection.insert_one(source.model_dump())
    print(f"✓ {len(SAMPLE_SOURCES)} sources created")

async def create_stories_and_clusters(workspace_id):
    cluster_ids = []
    source_names = [s["name"] for s in SAMPLE_SOURCES]
    
    for news in SAMPLE_NEWS:
        # Create ingested item
        item_id = generate_uuid()
        cluster_id = generate_uuid()
        
        item = IngestedItem(
            id=item_id,
            workspace_id=workspace_id,
            source_id=generate_uuid(),
            source_name=random.choice(source_names),
            source_type=random.choice([SourceType.RSS, SourceType.GOOGLE_NEWS]),
            source_url="https://example.com/news",
            canonical_url=f"https://example.com/news/{item_id[:8]}",
            title=news["title"],
            excerpt=news["summary"],
            language="tr",
            region="TR",
            category=news["category"],
            keywords=news["keywords"],
            source_trust_score=random.uniform(0.7, 0.95),
            content_hash=generate_uuid()[:32],
            status=ItemStatus.CLUSTERED,
            cluster_id=cluster_id,
            discovered_at=datetime.utcnow() - timedelta(hours=random.randint(1, 48))
        )
        await ingested_items_collection.insert_one(item.model_dump())
        
        # Create cluster
        risk = RiskLevel.LOW if news["category"] not in [ContentCategory.POLITICS, ContentCategory.HEALTH] else RiskLevel.MEDIUM
        ver_status = VerificationStatus.VERIFIED if risk == RiskLevel.LOW else VerificationStatus.MANUAL_REVIEW
        
        cluster = StoryCluster(
            id=cluster_id,
            workspace_id=workspace_id,
            title=news["title"],
            summary=news["summary"],
            main_category=news["category"],
            keywords=news["keywords"],
            language="tr",
            region="TR",
            item_ids=[item_id],
            item_count=random.randint(1, 5),
            primary_item_id=item_id,
            scores=ClusterScores(
                freshness=random.uniform(0.7, 1.0),
                source_quality=random.uniform(0.7, 0.95),
                cross_source_count=random.randint(1, 4),
                virality_potential=random.uniform(0.3, 0.8),
                emotional_pull=random.uniform(0.3, 0.7)
            ),
            trend_score=random.uniform(0.5, 0.95),
            trust_score=random.uniform(0.7, 0.95),
            risk_level=risk,
            status=ItemStatus.VERIFIED if ver_status == VerificationStatus.VERIFIED else ItemStatus.CLUSTERED,
            verification_status=ver_status,
            recommended_platforms=[Platform.X],
            created_at=datetime.utcnow() - timedelta(hours=random.randint(1, 24))
        )
        await story_clusters_collection.insert_one(cluster.model_dump())
        
        # Create verification record
        ver_record = VerificationRecord(
            id=generate_uuid(),
            cluster_id=cluster_id,
            status=ver_status,
            independent_source_count=random.randint(1, 4),
            reputable_source_count=random.randint(1, 3),
            risk_flags=[],
            is_hard_news=news["category"] in [ContentCategory.POLITICS, ContentCategory.FINANCE],
            requires_manual_review=ver_status == VerificationStatus.MANUAL_REVIEW,
            auto_publish_allowed=ver_status == VerificationStatus.VERIFIED
        )
        await verification_records_collection.insert_one(ver_record.model_dump())
        
        cluster_ids.append(cluster_id)
    
    print(f"✓ {len(SAMPLE_NEWS)} story clusters created")
    return cluster_ids

async def create_posts(cluster_ids, account_id, workspace_id, brand_id):
    post_ids = []
    
    for i, cluster_id in enumerate(cluster_ids[:7]):  # Create posts for first 7 clusters
        cluster = await story_clusters_collection.find_one({"id": cluster_id})
        if not cluster:
            continue
        
        post_id = generate_uuid()
        
        # Generate realistic Turkish post content
        hashtags = [kw.replace(" ", "") for kw in cluster.get("keywords", [])[:3]]
        
        post = GeneratedPost(
            id=post_id,
            cluster_id=cluster_id,
            account_id=account_id,
            workspace_id=workspace_id,
            brand_id=brand_id,
            platform=Platform.X,
            post_type="single" if i % 2 == 0 else "thread",
            main_text=f"🔔 {cluster['title']}\n\n{cluster.get('summary', '')[:200]}...\n\n" + " ".join([f"#{h}" for h in hashtags]),
            hook_line=cluster['title'][:100],
            hashtags=hashtags,
            cta_text="Detaylar için takipte kalın!",
            thread_posts=[
                f"1/ {cluster['title']}",
                f"2/ {cluster.get('summary', '')[:200]}",
                "3/ Bu gelişmeyi takip etmeye devam edeceğiz."
            ] if i % 2 == 1 else [],
            status=ItemStatus.GENERATED if i < 3 else ItemStatus.SCHEDULED if i < 5 else ItemStatus.PUBLISHED,
            discoverability_score=random.uniform(0.6, 0.9),
            hook_score=random.uniform(0.7, 0.95),
            scheduled_at=datetime.utcnow() + timedelta(hours=random.randint(1, 24)) if i >= 3 and i < 5 else None,
            published_at=datetime.utcnow() - timedelta(hours=random.randint(1, 48)) if i >= 5 else None,
            generation_metadata={"model": "gpt-5.2", "language": "tr"}
        )
        await generated_posts_collection.insert_one(post.model_dump())
        post_ids.append(post_id)
    
    print(f"✓ {len(post_ids)} generated posts created")
    return post_ids

async def create_schedules_and_logs(post_ids, account_id, workspace_id):
    schedule_count = 0
    log_count = 0
    
    for i, post_id in enumerate(post_ids):
        post = await generated_posts_collection.find_one({"id": post_id})
        if not post:
            continue
        
        # Create schedule for scheduled/published posts
        if post["status"] in ["scheduled", "published"]:
            schedule = Schedule(
                id=generate_uuid(),
                post_id=post_id,
                account_id=account_id,
                workspace_id=workspace_id,
                scheduled_at=post.get("scheduled_at") or post.get("published_at") or datetime.utcnow(),
                priority=random.randint(3, 8),
                status="completed" if post["status"] == "published" else "pending"
            )
            await schedules_collection.insert_one(schedule.model_dump())
            schedule_count += 1
            
            # Create publish log for published posts
            if post["status"] == "published":
                log = PublishLog(
                    id=generate_uuid(),
                    schedule_id=schedule.id,
                    post_id=post_id,
                    account_id=account_id,
                    workspace_id=workspace_id,
                    platform=Platform.X,
                    platform_post_id=f"mock_{generate_uuid()[:12]}",
                    platform_post_url=f"https://x.com/teknohabertr/status/{random.randint(1000000000, 9999999999)}",
                    status="success",
                    published_at=post.get("published_at") or datetime.utcnow()
                )
                await publish_logs_collection.insert_one(log.model_dump())
                log_count += 1
    
    print(f"✓ {schedule_count} schedules and {log_count} publish logs created")

async def create_analytics(post_ids, account_id, workspace_id):
    analytics_count = 0
    
    for post_id in post_ids:
        post = await generated_posts_collection.find_one({"id": post_id})
        if not post or post["status"] != "published":
            continue
        
        # Create multiple analytics snapshots over time
        for days_ago in [0, 1, 3]:
            snapshot = AnalyticsSnapshot(
                id=generate_uuid(),
                post_id=post_id,
                account_id=account_id,
                workspace_id=workspace_id,
                platform=Platform.X,
                captured_at=datetime.utcnow() - timedelta(days=days_ago),
                impressions=random.randint(500, 10000) * (3 - days_ago + 1),
                reach=random.randint(300, 8000) * (3 - days_ago + 1),
                engagement_count=random.randint(20, 500),
                engagement_rate=random.uniform(0.02, 0.08),
                likes=random.randint(10, 300),
                comments=random.randint(2, 50),
                shares=random.randint(5, 100),
                reposts=random.randint(2, 80),
                clicks=random.randint(10, 200)
            )
            await analytics_snapshots_collection.insert_one(snapshot.model_dump())
            analytics_count += 1
    
    print(f"✓ {analytics_count} analytics snapshots created")

if __name__ == "__main__":
    asyncio.run(seed_data())
