"""SignalForge AI News Engine - Pydantic Models"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
import uuid

def generate_uuid() -> str:
    return str(uuid.uuid4())

# ============== ENUMS ==============

class UserRole(str, Enum):
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"

class Platform(str, Enum):
    X = "x"
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"
    FACEBOOK = "facebook"

class OAuthVersion(str, Enum):
    OAUTH_1_0A = "1.0a"
    OAUTH_2_0 = "2.0"
    CUSTOM = "custom"

class IntegrationScope(str, Enum):
    SYSTEM = "system"
    WORKSPACE = "workspace"
    BRAND = "brand"
    ACCOUNT = "account"

class AIProviderType(str, Enum):
    RESEARCH = "research"
    WRITING = "writing"
    IMAGE = "image"
    AUDIO = "audio"

class AIProviderFamily(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    DEEPSEEK = "deepseek"
    OPENROUTER = "openrouter"
    HUGGINGFACE = "huggingface"
    STABILITY = "stability"
    REPLICATE = "replicate"
    FAL = "fal"
    ELEVENLABS = "elevenlabs"
    OLLAMA = "ollama"
    VLLM = "vllm"
    COMFYUI = "comfyui"
    CUSTOM = "custom"

class SourceType(str, Enum):
    RSS = "rss"
    GOOGLE_NEWS = "google_news"
    WEBHOOK = "webhook"
    MANUAL = "manual"
    API = "api"

class ItemStatus(str, Enum):
    NEW = "new"
    CLUSTERED = "clustered"
    VERIFIED = "verified"
    REJECTED = "rejected"
    GENERATED = "generated"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    FAILED = "failed"

class VerificationStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    MANUAL_REVIEW = "manual_review"
    REJECTED = "rejected"

class AutomationMode(str, Enum):
    MANUAL = "manual"
    SEMI_AUTO = "semi_auto"
    FULL_AUTO = "full_auto"

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ContentCategory(str, Enum):
    POLITICS = "politics"
    WORLD = "world"
    TECH = "tech"
    FINANCE = "finance"
    SPORTS = "sports"
    ENTERTAINMENT = "entertainment"
    LOCAL = "local"
    HEALTH = "health"
    SCIENCE = "science"
    BUSINESS = "business"
    LIFESTYLE = "lifestyle"
    OTHER = "other"

class VoiceStyle(str, Enum):
    NEUTRAL = "neutral"
    ENERGETIC = "energetic"
    CALM = "calm"
    URGENT = "urgent"
    AUTHORITATIVE = "authoritative"
    WITTY = "witty"
    DOCUMENTARY = "documentary"

class VisualStyle(str, Enum):
    EDITORIAL = "editorial"
    MODERN = "modern"
    DRAMATIC = "dramatic"
    CLEAN = "clean"
    DYNAMIC = "dynamic"
    MINIMALIST = "minimalist"

# ============== USER & WORKSPACE MODELS ==============

class UserBase(BaseModel):
    email: EmailStr
    name: str
    language: str = "tr"
    timezone: str = "Europe/Istanbul"

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: str = Field(default_factory=generate_uuid)
    hashed_password: str
    is_active: bool = True
    is_superadmin: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    language: str
    timezone: str
    is_active: bool
    is_superadmin: bool
    created_at: datetime

class WorkspaceBase(BaseModel):
    name: str
    description: Optional[str] = None
    default_language: str = "tr"
    default_timezone: str = "Europe/Istanbul"

class WorkspaceCreate(WorkspaceBase):
    pass

class Workspace(WorkspaceBase):
    id: str = Field(default_factory=generate_uuid)
    owner_id: str
    is_active: bool = True
    settings: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class WorkspaceMember(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    workspace_id: str
    user_id: str
    role: UserRole = UserRole.VIEWER
    joined_at: datetime = Field(default_factory=datetime.utcnow)

# ============== BRAND & ACCOUNT MODELS ==============

class BrandVoice(BaseModel):
    tone: str = "profesyonel"  # Turkish: professional
    style: str = "bilgilendirici"  # Turkish: informative
    personality: str = "güvenilir"  # Turkish: trustworthy
    banned_phrases: List[str] = Field(default_factory=list)
    preferred_phrases: List[str] = Field(default_factory=list)

class BrandBase(BaseModel):
    name: str
    description: Optional[str] = None
    niche: str
    target_audience: str
    primary_language: str = "tr"
    secondary_languages: List[str] = Field(default_factory=list)
    region: str = "TR"
    voice: BrandVoice = Field(default_factory=BrandVoice)
    preferred_categories: List[ContentCategory] = Field(default_factory=list)
    banned_topics: List[str] = Field(default_factory=list)
    keyword_targets: List[str] = Field(default_factory=list)
    image_style: VisualStyle = VisualStyle.EDITORIAL
    voice_style: VoiceStyle = VoiceStyle.NEUTRAL
    cta_preferences: List[str] = Field(default_factory=list)
    logo_url: Optional[str] = None
    watermark_enabled: bool = False

class BrandCreate(BrandBase):
    workspace_id: str

class Brand(BrandBase):
    id: str = Field(default_factory=generate_uuid)
    workspace_id: str
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class PostingWindow(BaseModel):
    start_hour: int = 9
    end_hour: int = 22
    days: List[int] = Field(default_factory=lambda: [0, 1, 2, 3, 4, 5, 6])  # 0=Monday

class ConnectedAccountBase(BaseModel):
    platform: Platform
    account_name: str
    account_username: str
    niche: str
    target_audience: str
    country: str = "TR"
    language: str = "tr"
    timezone: str = "Europe/Istanbul"
    automation_mode: AutomationMode = AutomationMode.SEMI_AUTO
    posting_frequency_max: int = 10  # per day
    posting_windows: List[PostingWindow] = Field(default_factory=lambda: [PostingWindow()])
    quiet_hours_start: int = 23
    quiet_hours_end: int = 7
    risk_tolerance: RiskLevel = RiskLevel.LOW
    preferred_sources: List[str] = Field(default_factory=list)
    banned_sources: List[str] = Field(default_factory=list)
    banned_topics: List[str] = Field(default_factory=list)
    approved_categories: List[ContentCategory] = Field(default_factory=list)
    default_cta_style: str = "soft"
    default_hashtag_count: int = 3
    thread_enabled: bool = True

class ConnectedAccountCreate(ConnectedAccountBase):
    brand_id: str
    access_token: Optional[str] = None  # Encrypted in DB
    refresh_token: Optional[str] = None
    token_expires_at: Optional[datetime] = None

class ConnectedAccount(ConnectedAccountBase):
    id: str = Field(default_factory=generate_uuid)
    brand_id: str
    workspace_id: str
    access_token_encrypted: Optional[str] = None
    refresh_token_encrypted: Optional[str] = None
    token_expires_at: Optional[datetime] = None
    is_connected: bool = False
    is_active: bool = True
    last_sync_at: Optional[datetime] = None
    connection_status: str = "disconnected"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# ============== SOURCE MODELS ==============

class SourceBase(BaseModel):
    name: str
    source_type: SourceType
    url: str
    description: Optional[str] = None
    language: str = "tr"
    region: str = "TR"
    categories: List[ContentCategory] = Field(default_factory=list)
    trust_score: float = 0.7  # 0-1
    is_active: bool = True
    fetch_interval_minutes: int = 15
    keywords: List[str] = Field(default_factory=list)
    exclude_keywords: List[str] = Field(default_factory=list)

class SourceCreate(SourceBase):
    workspace_id: str

class Source(SourceBase):
    id: str = Field(default_factory=generate_uuid)
    workspace_id: str
    last_fetched_at: Optional[datetime] = None
    fetch_error_count: int = 0
    last_error: Optional[str] = None
    items_fetched_total: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# ============== INGESTED ITEM MODELS ==============

class NamedEntity(BaseModel):
    text: str
    type: str  # PERSON, ORG, LOCATION, EVENT, etc.
    confidence: float = 1.0

class IngestedItemBase(BaseModel):
    source_id: str
    source_name: str
    source_type: SourceType
    source_url: str
    canonical_url: str
    title: str
    excerpt: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[datetime] = None
    language: str = "tr"
    region: str = "TR"
    category: Optional[ContentCategory] = None
    keywords: List[str] = Field(default_factory=list)
    named_entities: List[NamedEntity] = Field(default_factory=list)
    raw_text: Optional[str] = None
    source_trust_score: float = 0.7
    media_urls: List[str] = Field(default_factory=list)
    content_hash: str

class IngestedItem(IngestedItemBase):
    id: str = Field(default_factory=generate_uuid)
    workspace_id: str
    discovered_at: datetime = Field(default_factory=datetime.utcnow)
    status: ItemStatus = ItemStatus.NEW
    cluster_id: Optional[str] = None
    freshness_score: float = 1.0
    duplicate_of: Optional[str] = None
    processing_metadata: Dict[str, Any] = Field(default_factory=dict)

# ============== STORY CLUSTER MODELS ==============

class ClusterScores(BaseModel):
    freshness: float = 0.0
    source_quality: float = 0.0
    cross_source_count: int = 0
    virality_potential: float = 0.0
    emotional_pull: float = 0.0
    usefulness: float = 0.0
    controversy_risk: float = 0.0

class StoryClusterBase(BaseModel):
    title: str
    summary: Optional[str] = None
    main_category: ContentCategory
    subcategories: List[ContentCategory] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    named_entities: List[NamedEntity] = Field(default_factory=list)
    language: str = "tr"
    region: str = "TR"

class StoryCluster(StoryClusterBase):
    id: str = Field(default_factory=generate_uuid)
    workspace_id: str
    item_ids: List[str] = Field(default_factory=list)
    item_count: int = 0
    primary_item_id: Optional[str] = None
    scores: ClusterScores = Field(default_factory=ClusterScores)
    trend_score: float = 0.0
    trust_score: float = 0.0
    publish_priority: float = 0.0
    risk_level: RiskLevel = RiskLevel.LOW
    status: ItemStatus = ItemStatus.NEW
    verification_status: VerificationStatus = VerificationStatus.PENDING
    recommended_platforms: List[Platform] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    first_seen_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated_at: datetime = Field(default_factory=datetime.utcnow)

# ============== VERIFICATION MODELS ==============

class FactualClaim(BaseModel):
    claim: str
    sources: List[str] = Field(default_factory=list)
    confidence: float = 0.0
    is_verified: bool = False

class EvidencePacket(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    cluster_id: str
    source_list: List[Dict[str, Any]] = Field(default_factory=list)
    timestamps: List[datetime] = Field(default_factory=list)
    consensus_summary: Optional[str] = None
    contradiction_summary: Optional[str] = None
    factual_claims: List[FactualClaim] = Field(default_factory=list)
    confidence_score: float = 0.0
    risk_notes: List[str] = Field(default_factory=list)
    suggested_review_level: str = "auto"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class VerificationRecord(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    cluster_id: str
    status: VerificationStatus
    independent_source_count: int = 0
    reputable_source_count: int = 0
    evidence_packet_id: Optional[str] = None
    risk_flags: List[str] = Field(default_factory=list)
    is_hard_news: bool = False
    requires_manual_review: bool = False
    auto_publish_allowed: bool = False
    reviewer_id: Optional[str] = None
    reviewer_notes: Optional[str] = None
    verified_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

# ============== CONTENT GENERATION MODELS ==============

class ContentVariant(BaseModel):
    variant_id: str = Field(default_factory=generate_uuid)
    variant_type: str  # hook, caption, cta, visual_prompt, voice_style
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class GeneratedPostBase(BaseModel):
    platform: Platform
    post_type: str  # single, thread, reel, carousel, story
    main_text: str
    hook_line: str
    hashtags: List[str] = Field(default_factory=list)
    cta_text: Optional[str] = None
    link_url: Optional[str] = None
    thread_posts: List[str] = Field(default_factory=list)  # For threads
    variants: List[ContentVariant] = Field(default_factory=list)

class GeneratedPost(GeneratedPostBase):
    id: str = Field(default_factory=generate_uuid)
    cluster_id: str
    account_id: str
    workspace_id: str
    brand_id: str
    status: ItemStatus = ItemStatus.GENERATED
    discoverability_score: float = 0.0
    hook_score: float = 0.0
    selected_variant_ids: List[str] = Field(default_factory=list)
    asset_ids: List[str] = Field(default_factory=list)
    audio_id: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    published_at: Optional[datetime] = None
    platform_post_id: Optional[str] = None
    generation_metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# ============== ASSET MODELS ==============

class GeneratedAsset(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    cluster_id: str
    post_id: Optional[str] = None
    workspace_id: str
    asset_type: str  # image, video, graphic
    prompt: str
    negative_prompt: Optional[str] = None
    style_tag: VisualStyle
    aspect_ratio: str  # 16:9, 1:1, 9:16, 4:5
    dimensions: Dict[str, int] = Field(default_factory=dict)  # width, height
    asset_url: Optional[str] = None
    asset_base64: Optional[str] = None
    is_fallback: bool = False
    generation_metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

class GeneratedAudio(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    cluster_id: str
    post_id: Optional[str] = None
    workspace_id: str
    audio_type: str  # voiceover, music, sound_effect
    voice_style: VoiceStyle
    script: str
    duration_seconds: Optional[float] = None
    audio_url: Optional[str] = None
    pace_recommendation: str = "normal"
    music_mood: Optional[str] = None
    retention_cues: List[Dict[str, Any]] = Field(default_factory=list)
    subtitle_timing: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)

# ============== SCHEDULE & PUBLISH MODELS ==============

class ScheduleBase(BaseModel):
    post_id: str
    account_id: str
    scheduled_at: datetime
    priority: int = 5  # 1-10, higher = more important

class Schedule(ScheduleBase):
    id: str = Field(default_factory=generate_uuid)
    workspace_id: str
    status: str = "pending"  # pending, processing, completed, failed, cancelled
    retry_count: int = 0
    max_retries: int = 3
    last_error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class PublishLog(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    schedule_id: str
    post_id: str
    account_id: str
    workspace_id: str
    platform: Platform
    platform_post_id: Optional[str] = None
    platform_post_url: Optional[str] = None
    status: str  # success, failed, partial
    published_at: datetime = Field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None
    response_data: Dict[str, Any] = Field(default_factory=dict)

# ============== ANALYTICS MODELS ==============

class AnalyticsSnapshot(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    post_id: str
    account_id: str
    workspace_id: str
    platform: Platform
    captured_at: datetime = Field(default_factory=datetime.utcnow)
    impressions: int = 0
    reach: int = 0
    engagement_count: int = 0
    engagement_rate: float = 0.0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0
    reposts: int = 0
    clicks: int = 0
    video_views: int = 0
    watch_time_seconds: float = 0.0
    completion_rate: float = 0.0
    follower_change: int = 0
    raw_data: Dict[str, Any] = Field(default_factory=dict)

# ============== REVIEW & SAFETY MODELS ==============

class ReviewAction(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    entity_type: str  # cluster, post, schedule
    entity_id: str
    action: str  # approve, reject, edit, pause, unpause, delete
    reviewer_id: str
    previous_status: str
    new_status: str
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class SafetyFlag(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    entity_type: str
    entity_id: str
    flag_type: str  # political, crisis, violence, health, legal, defamation, hate, explicit
    severity: RiskLevel
    description: str
    is_resolved: bool = False
    resolved_by: Optional[str] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

# ============== A/B TEST MODELS ==============

class ABTest(BaseModel):
    id: str = Field(default_factory=generate_uuid)
    workspace_id: str
    name: str
    test_type: str  # hook, caption, cta, visual, voice
    variants: List[Dict[str, Any]] = Field(default_factory=list)
    winning_variant_id: Optional[str] = None
    status: str = "running"  # running, completed, cancelled
    start_at: datetime = Field(default_factory=datetime.utcnow)
    end_at: Optional[datetime] = None
    results: Dict[str, Any] = Field(default_factory=dict)

# ============== AUTH MODELS ==============

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# ============== SYSTEM SETTINGS MODELS ==============

class SystemSettings(BaseModel):
    """Per-installation global configuration for self-hosted deployment"""
    id: str = Field(default_factory=generate_uuid)
    installation_id: str = Field(default_factory=generate_uuid)
    app_name: str = "SignalForge AI News Engine"
    app_domain: str = "http://localhost:3000"
    admin_email: Optional[str] = None
    default_timezone: str = "Europe/Istanbul"
    default_language: str = "tr"
    mock_mode_default: bool = False
    allowed_platforms: List[Platform] = Field(default_factory=lambda: [Platform.X, Platform.INSTAGRAM, Platform.TIKTOK, Platform.FACEBOOK])
    allowed_ai_providers: List[str] = Field(default_factory=list)
    deployment_type: str = "self_hosted"  # self_hosted, cloud, saas
    branding: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class SystemSettingsUpdate(BaseModel):
    app_name: Optional[str] = None
    app_domain: Optional[str] = None
    admin_email: Optional[str] = None
    default_timezone: Optional[str] = None
    default_language: Optional[str] = None
    mock_mode_default: Optional[bool] = None
    allowed_platforms: Optional[List[Platform]] = None
    branding: Optional[Dict[str, Any]] = None

# ============== PLATFORM INTEGRATION MODELS ==============

class PlatformIntegrationBase(BaseModel):
    """Platform integration configuration with encrypted credentials"""
    platform_type: Platform
    display_name: str
    oauth_version: OAuthVersion = OAuthVersion.OAUTH_2_0
    # Credentials - will be encrypted before storage
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    access_token: Optional[str] = None
    access_token_secret: Optional[str] = None
    refresh_token: Optional[str] = None
    bearer_token: Optional[str] = None
    # OAuth config
    redirect_uri: Optional[str] = None
    callback_url: Optional[str] = None
    scopes: List[str] = Field(default_factory=list)
    # Scope management
    scope: IntegrationScope = IntegrationScope.SYSTEM
    scope_id: Optional[str] = None  # workspace_id, brand_id, or account_id
    # Status
    is_active: bool = False
    is_configured: bool = False
    test_status: Optional[str] = None  # success, failed, not_tested
    test_message: Optional[str] = None
    last_tested_at: Optional[datetime] = None
    # Additional settings
    custom_settings: Dict[str, Any] = Field(default_factory=dict)

class PlatformIntegrationCreate(PlatformIntegrationBase):
    pass

class PlatformIntegration(PlatformIntegrationBase):
    id: str = Field(default_factory=generate_uuid)
    # Encrypted fields (stored separately)
    encrypted_credentials: Dict[str, str] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[str] = None

class PlatformIntegrationResponse(BaseModel):
    """Response model that masks secrets"""
    id: str
    platform_type: Platform
    display_name: str
    oauth_version: OAuthVersion
    scope: IntegrationScope
    scope_id: Optional[str]
    is_active: bool
    is_configured: bool
    test_status: Optional[str]
    test_message: Optional[str]
    last_tested_at: Optional[datetime]
    redirect_uri: Optional[str]
    callback_url: Optional[str]
    scopes: List[str]
    # Masked credentials (for display)
    has_api_key: bool = False
    has_api_secret: bool = False
    has_client_id: bool = False
    has_client_secret: bool = False
    has_access_token: bool = False
    created_at: datetime
    updated_at: datetime

# ============== AI PROVIDER MODELS ==============

class AIProviderBase(BaseModel):
    """AI Provider configuration for flexible model selection"""
    provider_type: AIProviderType
    provider_family: AIProviderFamily
    provider_name: str  # e.g., "OpenAI GPT-4", "Gemini Pro", "Local Ollama"
    model_name: str  # e.g., "gpt-4", "gemini-2.0-flash-exp", "llama3.2"
    # API Configuration
    api_base_url: Optional[str] = None  # For OpenAI-compatible endpoints
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    # Provider-specific settings
    provider_settings: Dict[str, Any] = Field(default_factory=dict)
    # Performance & reliability
    timeout_seconds: int = 30
    max_retries: int = 3
    retry_delay_seconds: int = 2
    rate_limit_per_minute: Optional[int] = None
    # Scope
    scope: IntegrationScope = IntegrationScope.SYSTEM
    scope_id: Optional[str] = None
    # Status
    is_active: bool = False
    is_default: bool = False
    fallback_provider_id: Optional[str] = None
    # Health
    health_status: str = "unknown"  # healthy, degraded, down, unknown
    test_status: Optional[str] = None
    last_tested_at: Optional[datetime] = None
    last_used_at: Optional[datetime] = None
    total_requests: int = 0
    failed_requests: int = 0

class AIProviderCreate(AIProviderBase):
    pass

class AIProvider(AIProviderBase):
    id: str = Field(default_factory=generate_uuid)
    encrypted_credentials: Dict[str, str] = Field(default_factory=dict)
    discovered_models: List[Dict[str, Any]] = Field(default_factory=list)
    models_fetched_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[str] = None

class AIProviderResponse(BaseModel):
    """Response model that masks secrets"""
    id: str
    provider_type: AIProviderType
    provider_family: AIProviderFamily
    provider_name: str
    model_name: str
    api_base_url: Optional[str]
    scope: IntegrationScope
    scope_id: Optional[str]
    is_active: bool
    is_default: bool
    fallback_provider_id: Optional[str]
    health_status: str
    test_status: Optional[str]
    last_tested_at: Optional[datetime]
    last_used_at: Optional[datetime]
    total_requests: int
    failed_requests: int
    discovered_models: List[Dict[str, Any]] = Field(default_factory=list)
    models_fetched_at: Optional[datetime]
    # Masked
    has_api_key: bool = False
    has_api_secret: bool = False
    provider_settings: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

# ============== TASK-BASED AI MODEL MAPPING ==============

class AITaskType(str, Enum):
    """Specific AI tasks for granular provider selection"""
    # Research tasks
    NEWS_RESEARCH = "news_research"
    SUMMARIZATION = "summarization"
    REWRITING = "rewriting"
    VERIFICATION = "verification"
    SIGNAL_ANALYSIS = "signal_analysis"
    # Writing tasks
    X_POST_GENERATION = "x_post_generation"
    X_THREAD_GENERATION = "x_thread_generation"
    INSTAGRAM_CAPTION = "instagram_caption"
    TIKTOK_SCRIPT = "tiktok_script"
    FACEBOOK_POST = "facebook_post"
    FACEBOOK_CAPTION = "facebook_caption"
    TITLE_GENERATION = "title_generation"
    HASHTAG_GENERATION = "hashtag_generation"
    # Image tasks
    NEWS_IMAGE = "news_image"
    THUMBNAIL = "thumbnail"
    SOCIAL_MEDIA_IMAGE = "social_media_image"
    # Audio tasks
    VOICEOVER = "voiceover"
    TTS = "tts"

class AIProviderMapping(BaseModel):
    """Maps specific tasks to AI providers with fallback chain"""
    id: str = Field(default_factory=generate_uuid)
    task_type: AITaskType
    primary_provider_id: str
    fallback_provider_ids: List[str] = Field(default_factory=list)
    # Scope
    scope: IntegrationScope = IntegrationScope.SYSTEM
    scope_id: Optional[str] = None
    # Status
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# ============== PROVIDER USAGE LOG ==============

class ProviderUsageLog(BaseModel):
    """Log for tracking AI provider usage and fallback events"""
    id: str = Field(default_factory=generate_uuid)
    provider_id: str
    task_type: AITaskType
    request_type: str  # primary, fallback
    status: str  # success, failed, timeout
    error_message: Optional[str] = None
    response_time_ms: Optional[float] = None
    tokens_used: Optional[int] = None
    cost_estimate: Optional[float] = None
    fallback_triggered: bool = False
    fallback_reason: Optional[str] = None
    workspace_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
