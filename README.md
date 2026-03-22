# SignalForge AI News Engine

**Yapay Zeka Destekli Haber Otomasyonu Platformu**

SignalForge, otonom haber keşfi, doğrulama, Türkçe içerik üretimi ve çoklu platform yayınlama için tasarlanmış üretim kalitesinde bir SaaS platformudur.

## 🚀 Özellikler

### Haber Toplama & İşleme
- **Kaynak Yönetimi**: RSS feed'leri ve Google News RSS entegrasyonu
- **İçerik Toplama**: Otomatik haber toplama ve deduplikasyon
- **Kümeleme**: Benzer haberleri otomatik gruplama
- **Doğrulama**: Risk değerlendirme ve çoklu kaynak doğrulama

### AI İçerik Üretimi
- **Türkçe Post Üretimi**: GPT-5.2 ile platform-native içerik
- **Thread Desteği**: X (Twitter) için thread formatı
- **Görsel Üretimi**: Gemini Nano Banana mimarisi (hazır)
- **Ses Stratejisi**: Seslendirme script ve altyazı zamanlaması

### Yayınlama & Analitik
- **Zamanlama**: Akıllı zamanlama ve kuyruk yönetimi
- **Yayınlama**: X platformu desteği (Instagram/TikTok mimarisi hazır)
- **Analitik**: Performans takibi ve trend analizi
- **Dashboard**: Türkçe admin paneli

## 🔧 Teknoloji Stack

- **Backend**: FastAPI, Python 3.11
- **Frontend**: React 18, Tailwind CSS
- **Database**: MongoDB
- **AI**: Emergent LLM (GPT-5.2, Gemini)

## 📋 Kurulum

### Gereksinimler
- Python 3.11+
- Node.js 18+
- MongoDB

### Backend
```bash
cd backend
pip install -r requirements.txt
python server.py
```

### Frontend
```bash
cd frontend
yarn install
yarn start
```

## 🔐 Demo Hesabı

```
Email: demo@signalforge.com
Şifre: Demo123456
```

## 📁 Proje Yapısı

```
/app
├── backend/
│   ├── server.py           # Ana FastAPI uygulaması
│   ├── database.py         # MongoDB bağlantısı
│   ├── models.py           # Pydantic modelleri
│   ├── auth.py             # JWT kimlik doğrulama
│   ├── services/           # İş mantığı servisleri
│   │   ├── user_service.py
│   │   ├── ingestion_service.py
│   │   ├── clustering_service.py
│   │   ├── content_service.py
│   │   ├── image_service.py
│   │   ├── audio_service.py
│   │   ├── scheduling_service.py
│   │   ├── analytics_service.py
│   │   └── brand_service.py
│   └── routes/             # API endpoint'leri
│       ├── auth_routes.py
│       ├── source_routes.py
│       ├── story_routes.py
│       ├── content_routes.py
│       ├── schedule_routes.py
│       ├── brand_routes.py
│       └── analytics_routes.py
└── frontend/
    └── src/
        ├── pages/          # React sayfaları
        ├── components/     # UI bileşenleri
        ├── contexts/       # React context'leri
        ├── services/       # API çağrıları
        └── i18n/           # Türkçe çeviriler
```

## 🔌 API Endpoints

| Endpoint | Açıklama |
|----------|----------|
| POST /api/auth/register | Kullanıcı kaydı |
| POST /api/auth/login | Giriş |
| GET /api/sources | Kaynak listesi |
| POST /api/sources/run-ingestion | İçerik toplama |
| GET /api/stories/clusters | Haber kümeleri |
| POST /api/content/generate-post | Post üretimi |
| POST /api/schedule | Zamanlama |
| GET /api/analytics/dashboard | Dashboard verisi |

## ⚠️ Önemli Notlar

### Mock Durumları
- **X (Twitter) Yayınlama**: Mock modda çalışıyor (gerçek API credential'ları gerekiyor)
- **Görsel Üretimi**: Fallback grafik kullanıyor (production'da Gemini aktif)
- **Hesap Bağlantısı**: Mock bağlantı (OAuth entegrasyonu gerekiyor)

### Güvenlik
- Sadece onaylı ve uyumlu veri kanalları kullanılmakta
- Telif hakkı korumalı görseller kullanılmamakta
- Platform kurallarına uyum sağlanmakta

## 📊 Veritabanı Şeması

- users
- workspaces
- workspace_members
- brands
- connected_accounts
- sources
- ingested_items
- story_clusters
- verification_records
- generated_posts
- generated_assets
- generated_audio
- schedules
- publish_logs
- analytics_snapshots

## 🔜 Sonraki Adımlar

1. X (Twitter) OAuth entegrasyonu
2. Instagram API entegrasyonu
3. TikTok API entegrasyonu
4. Gerçek Gemini Nano Banana görsel üretimi
5. Otomatik zamanlama döngüsü (cron)
6. A/B test sistemi
7. Webhook desteği

---

**Made with ❤️ for Turkish news automation**
