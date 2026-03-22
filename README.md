# 🚀 SignalForge AI News Engine

> **Otonom AI destekli haber keşfi, doğrulama ve çoklu platform yayınlama motoru**

SignalForge, haber içeriklerini otomatik olarak keşfeden, doğrulayan, görselleştiren ve X, Instagram, TikTok, Facebook gibi platformlarda yayınlayan self-hosted AI uygulamasıdır.

---

## ✨ Özellikler

### 🤖 AI-Powered Content Pipeline
- **Otonom Haber Keşfi**: RSS, API ve web scraping ile otomatik kaynak toplama
- **Akıllı Clustering**: Benzer haberleri otomatik gruplandırma
- **AI Doğrulama**: Yapay zeka destekli fact-checking ve güvenilirlik analizi
- **Çoklu Format İçerik Üretimi**: X post, Instagram caption, TikTok script, Facebook post

### 🎨 Multi-Provider AI Framework
- **Hosted Providers**: OpenAI GPT-4, Gemini, Claude, DeepSeek, Replicate, Fal.ai
- **Self-Hosted Models**: Ollama, vLLM, ComfyUI, custom endpoints
- **Task-Based Selection**: Her görev için farklı model atama (research, writing, image, audio)
- **Fallback Logic**: Primary provider başarısız olursa otomatik fallback

### 📱 Multi-Platform Publishing
- **X (Twitter)**: OAuth 2.0, tweet & thread publishing
- **Instagram**: Graph API, feed & story publishing
- **TikTok**: Video upload & publishing
- **Facebook**: Page management & posting

### 🔐 Self-Hosted & Secure
- **Customer-Hosted Deployment**: Her müşteri kendi sunucusuna kurar
- **Encrypted Credentials**: AES-256 encryption ile güvenli credential storage
- **Admin Panel**: Tüm entegrasyonlar panelden yönetilir
- **Docker Support**: Tek komutla kurulum

### 📊 Advanced Features
- **Otomasyon**: Zamanlanmış yayınlama, background jobs
- **Manuel Review**: İçerik onay akışı
- **Brand Management**: Çoklu marka ve hesap yönetimi
- **Analytics**: Detaylı performans metrikleri

---

## 🏗️ Mimari

```
┌─────────────────────────────────────────────────────────┐
│                    SELF-HOSTED DEPLOYMENT                │
│                  (Customer's VPS/Server)                 │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  Frontend   │  │   Backend    │  │   MongoDB    │   │
│  │   React     │◄─┤   FastAPI    │◄─┤   Database   │   │
│  │   :3000     │  │   :8001      │  │   :27017     │   │
│  └─────────────┘  └──────────────┘  └──────────────┘   │
│         │                 │                              │
│         │                 │                              │
│         ▼                 ▼                              │
│  ┌─────────────────────────────────────────┐            │
│  │      Platform Integration Layer          │            │
│  │  (Dynamic OAuth, Encrypted Credentials)  │            │
│  └─────────────────────────────────────────┘            │
│         │                                                │
│         ▼                                                │
│  ┌──────┬──────────┬──────────┬──────────┐             │
│  │  X   │Instagram │ TikTok   │ Facebook │             │
│  └──────┴──────────┴──────────┴──────────┘             │
│                                                           │
│  ┌─────────────────────────────────────────┐            │
│  │       AI Provider Abstraction            │            │
│  │     (Task-based, Multi-provider)         │            │
│  └─────────────────────────────────────────┘            │
│         │                                                │
│         ▼                                                │
│  ┌──────┬────────┬─────────┬───────┬────────┐          │
│  │OpenAI│ Gemini │ Claude  │Ollama │ vLLM   │          │
│  └──────┴────────┴─────────┴───────┴────────┘          │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

**Deployment Model**: Self-hosted first, SaaS-ready architecture

---

## 🚀 Hızlı Başlangıç

### Gereksinimler
- Docker 24.0+
- Docker Compose v2.0+
- 4GB RAM (minimum), 8GB+ (önerilen)

### Kurulum (5 dakika)

```bash
# 1. Repository'yi klonlayın
git clone https://github.com/your-repo/signalforge.git
cd signalforge

# 2. Otomatik kurulum
chmod +x setup.sh
./setup.sh

# 3. Tarayıcıda açın
# http://localhost:3000
```

### İlk Adımlar

1. **Kayıt Olun**: İlk kullanıcı otomatik superadmin olur
2. **Platform Entegrasyonları**: Admin Panel → Platform Entegrasyonları
   - X, Instagram, TikTok, Facebook credentials girin
3. **AI Provider**: Admin Panel → AI Provider
   - OpenAI, Gemini, Ollama vs. ekleyin
4. **Haber Kaynakları**: RSS feed'leri ekleyin
5. **Marka Oluşturun**: Sosyal medya hesaplarınızı bağlayın
6. **İçerik Üretin**: Otomatik haber analizi ve post oluşturma

Detaylı kurulum için: [INSTALL.md](./INSTALL.md)

---

## 🎯 Kullanım Senaryoları

### Senaryo 1: Haber Ajansı
- 50+ RSS kaynağından otomatik haber toplama
- AI ile doğrulama ve fact-checking
- Çoklu dilde içerik üretimi
- X, Instagram, Facebook'ta eş zamanlı yayınlama

### Senaryo 2: Sosyal Medya Ajansı
- Farklı markalar için ayrı brand profilleri
- Her marka için özel AI model seçimi
- Zamanlanmış yayınlama
- Performans analytics

### Senaryo 3: Bağımsız Gazeteci/Creator
- Kendi VPS'inde kurulum
- Kendi AI modellerini (Ollama) kullanma
- Manuel review ve onay akışı
- Maliyet kontrolü

---

## 📖 Dokümantasyon

- **[Kurulum Kılavuzu](./INSTALL.md)**: Detaylı VPS deployment
- **[API Dokümantasyonu](http://localhost:8001/docs)**: FastAPI Swagger UI
- **[Mimari Dokümantasyon](#)**: System design & data flow

---

## 🔐 Güvenlik

- ✅ AES-256 credential encryption
- ✅ JWT-based authentication
- ✅ CORS protection
- ✅ Secret masking in UI
- ✅ Environment-based secrets
- ✅ Role-based access control

---

## 🛠️ Teknoloji Stack

**Backend:**
- FastAPI (Python 3.11+)
- MongoDB (Motor async driver)
- Cryptography (AES-256)
- HTTPx (async HTTP)

**Frontend:**
- React 18
- Tailwind CSS
- Shadcn UI
- i18n (Türkçe + Multi-language)

**Infrastructure:**
- Docker & Docker Compose
- Nginx (reverse proxy)
- Supervisor (process management)

**AI Integrations:**
- OpenAI API
- Google Gemini API
- Anthropic Claude API
- Ollama (self-hosted)
- vLLM (self-hosted)
- OpenAI-compatible endpoints

**Social Media APIs:**
- Twitter API v2
- Instagram Graph API
- TikTok API
- Facebook Graph API

---

## 📊 Roadmap

### ✅ Phase 1 (Tamamlandı)
- ✅ Clean MVP architecture
- ✅ Turkish UI translation
- ✅ Platform integration framework
- ✅ AI provider abstraction layer
- ✅ Encrypted credential storage
- ✅ Admin panel (Integrations, AI Providers, System Settings)
- ✅ Self-hosted deployment support

### 🔄 Phase 2 (Devam Ediyor)
- [ ] Real X (Twitter) OAuth & publishing
- [ ] Background jobs (Celery/APScheduler)
- [ ] Real Gemini Nano Banana image generation
- [ ] Strengthen manual review workflow

### 📅 Phase 3
- [ ] Instagram production integration
- [ ] TikTok production integration
- [ ] Facebook production integration
- [ ] AI voiceover & audio pipeline

### 🔮 Phase 4
- [ ] Trend detection & signal analysis
- [ ] Multi-language content generation
- [ ] Advanced analytics dashboard
- [ ] Mobile app (React Native)

---

## 🤝 Katkıda Bulunma

SignalForge açık kaynak değil, ancak feature request ve bug report'ları kabul edilmektedir.

---

## 📄 Lisans

Proprietary - Self-hosted deployment license

---

## 💼 Ticari Kullanım

SignalForge'u müşterilerinize satabilir veya hizmet olarak sunabilirsiniz:
- ✅ Her müşteri kendi sunucusuna kurar
- ✅ Kendi API credentials'larını yönetir
- ✅ Kendi verilerini kontrol eder
- ✅ Bağımsız deployment

---

## 📞 Destek

- **Email**: support@signalforge.ai
- **Documentation**: [docs.signalforge.ai](#)
- **GitHub Issues**: Bug reports & feature requests

---

**Made with ⚡ by SignalForge Team**
