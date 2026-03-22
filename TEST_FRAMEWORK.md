# SignalForge Self-Hosted Framework - Test Guide

## ✅ Tamamlanan Testler

### 1. Backend API Tests
- ✅ `/api/health` - Health check working
- ✅ `/api/auth/login` - Authentication working
- ✅ `/api/admin/integrations` - List integrations (GET)
- ✅ `/api/admin/integrations` - Create integration (POST)
- ✅ `/api/admin/integrations/{id}/test` - Test connection
- ✅ `/api/admin/integrations/{id}/toggle` - Activate/deactivate
- ✅ `/api/admin/ai-providers` - List AI providers (GET)
- ✅ `/api/admin/ai-providers` - Create AI provider (POST)
- ✅ `/api/admin/ai-providers/{id}/test` - Test provider
- ✅ `/api/admin/ai-providers/{id}/toggle` - Activate/deactivate
- ✅ `/api/admin/ai-providers/{id}/set-default` - Set as default
- ✅ `/api/admin/system/settings` - Get system settings (GET)
- ✅ `/api/admin/system/info` - Public installation info

### 2. Encryption Tests
- ✅ Credentials encrypted in MongoDB (verified via mongosh)
- ✅ Client ID encrypted: Z0FBQUFBQnB...
- ✅ Client Secret encrypted: Z0FBQUFBQnB...
- ✅ API Key encrypted: Z0FBQUFBQnB...
- ✅ Secret masking in API responses (has_client_id: true, but value masked)

### 3. Frontend UI Tests
- ✅ Login page loading
- ✅ Dashboard loading
- ✅ Admin navigation section visible ("YÖNETİM")
- ✅ Platform Entegrasyonları page loading
- ✅ All 4 platforms displayed (X, Instagram, TikTok, Facebook)
- ✅ X configuration modal opens
- ✅ OAuth version selector working
- ✅ Secret fields with show/hide toggle
- ✅ Redirect URI auto-generated
- ✅ AI Provider page loading with 4 tabs
- ✅ Writing tab showing Gemini provider with badges
- ✅ "Yeni Provider Ekle" button working
- ✅ Sistem Ayarları page loading

### 4. Data Model Tests
- ✅ PlatformIntegration model created
- ✅ AIProvider model created
- ✅ AIProviderMapping model created
- ✅ SystemSettings model created
- ✅ Scope hierarchy defined (account > brand > workspace > system)
- ✅ First user auto-superadmin logic implemented

## 🔄 Sırada Test Edilecek

### Integration Resolver Tests
```bash
# Test scope resolution
# Should return system-level X integration
curl -X GET "$API_URL/api/oauth/x/authorize"
```

### AI Provider Resolver Tests
```python
# Test task-based provider selection
from services.ai_provider_resolver import ai_provider_resolver
from models import AITaskType

provider = await ai_provider_resolver.resolve_provider_for_task(
    task_type=AITaskType.X_POST_GENERATION,
    workspace_id="test_workspace"
)
```

### Platform Publisher Tests
```python
# Test X publishing with new framework
from services.platform_publisher import platform_publisher
from models import Platform

result = await platform_publisher.publish(
    platform=Platform.X,
    content={"main_text": "Test tweet"},
    account_id="test_account",
    brand_id="test_brand",
    workspace_id="test_workspace",
    mock_mode=True  # Use mock mode without real credentials
)
```

## 📝 Manuel Test Checklist

### Platform Integration Flow
- [ ] Admin → Platform Entegrasyonları → X kartı → Yapılandır
- [ ] Client ID & Secret gir
- [ ] Redirect URI kontrol et
- [ ] Scopes seç
- [ ] Kaydet
- [ ] Test Bağlantısı yap (mock credentials ile fail beklenir)
- [ ] Aktif/Pasif toggle çalışıyor mu?

### AI Provider Flow
- [ ] Admin → AI Provider → Writing tab → Yeni Provider Ekle
- [ ] Hosted API seç (OpenAI)
- [ ] Model adı gir (gpt-4o)
- [ ] API Key gir
- [ ] Kaydet
- [ ] Test Et
- [ ] Default Yap
- [ ] Fallback provider seç

### System Settings Flow
- [ ] Admin → Sistem Ayarları
- [ ] App Domain değiştir
- [ ] Timezone değiştir
- [ ] Kaydet
- [ ] Değişiklikler kalıcı mı kontrol et

## 🚀 Next Steps for Full Production

1. **Real X OAuth Flow**:
   - User provides real Twitter Developer credentials
   - OAuth authorize → callback → token exchange
   - Encrypted token storage
   - Real tweet publishing

2. **AI Provider Integration**:
   - Update content_service.py to use ai_provider_resolver
   - Fallback logic implementation
   - Usage logging

3. **Background Jobs**:
   - Celery/APScheduler setup
   - Automated ingestion
   - Scheduled publishing

4. **Additional Platforms**:
   - Instagram Graph API implementation
   - TikTok API implementation
   - Facebook Graph API implementation

