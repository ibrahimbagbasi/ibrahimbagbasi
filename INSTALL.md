# SignalForge AI News Engine
## Self-Hosted Installation Guide

SignalForge, yapay zeka destekli otonom haber keşfi, doğrulama ve çoklu platform yayınlama motoru.

---

## 🎯 Deployment Modeli

SignalForge **self-hosted / customer-hosted** model ile tasarlanmıştır:
- Her müşteri kendi VPS/sunucusuna kurar
- Kendi domain, database ve secret'larını yönetir
- Kendi sosyal medya API credentials'larını panelden girer
- Kendi AI provider'larını (OpenAI, Gemini, Ollama, vLLM vs.) ekler
- Multi-tenant SaaS değil, bağımsız kurulum modeli

---

## 📋 Sistem Gereksinimleri

### Minimum
- **CPU**: 2 vCPU
- **RAM**: 4 GB
- **Disk**: 20 GB SSD
- **OS**: Ubuntu 20.04+ / Debian 11+ / CentOS 8+

### Önerilen (Production)
- **CPU**: 4 vCPU
- **RAM**: 8 GB
- **Disk**: 50 GB SSD
- **OS**: Ubuntu 22.04 LTS

### Yazılım Gereksinimleri
- Docker 24.0+
- Docker Compose v2.0+
- Python 3.11+ (opsiyonel, local development için)
- Node.js 18+ (opsiyonel, local development için)

---

## 🚀 Hızlı Kurulum (Docker)

### 1. Repository'yi İndirin
```bash
git clone https://github.com/your-repo/signalforge.git
cd signalforge
```

### 2. Otomatik Kurulum
```bash
chmod +x setup.sh
./setup.sh
```

Bu script:
- `.env` dosyalarını oluşturur
- Güvenli secret'lar generate eder
- Docker container'ları başlatır
- Servisleri kontrol eder

### 3. Tarayıcıda Açın
```
http://localhost:3000
```

İlk kayıt olan kullanıcı otomatik olarak **superadmin** olur.

---

## 🔧 Manuel Kurulum

### 1. Environment Dosyalarını Hazırlayın

**Backend** (`backend/.env`):
```bash
# Database
MONGO_URL="mongodb://mongodb:27017"
DB_NAME="signalforge"

# Security (generate random secrets)
JWT_SECRET="your-random-jwt-secret-min-32-chars"
ENCRYPTION_MASTER_KEY="your-random-encryption-key"

# App Config
APP_NAME="SignalForge AI News Engine"
APP_DOMAIN="http://localhost:3000"
TIMEZONE="Europe/Istanbul"

# CORS
CORS_ORIGINS="*"
```

**Frontend** (`frontend/.env`):
```bash
REACT_APP_BACKEND_URL=http://localhost:8001
```

### 2. Docker ile Başlatın
```bash
docker-compose up -d
```

### 3. Logları İzleyin
```bash
docker-compose logs -f
```

### 4. Servis Durumunu Kontrol Edin
```bash
# Backend health check
curl http://localhost:8001/api/health

# Frontend
curl http://localhost:3000
```

---

## ⚙️ Production Deployment (VPS)

### Domain ve SSL Kurulumu

1. **Domain DNS Ayarları**:
   ```
   A Record: yourdomain.com → Your_Server_IP
   A Record: api.yourdomain.com → Your_Server_IP
   ```

2. **Nginx Reverse Proxy**:
   ```nginx
   # Frontend
   server {
       listen 80;
       server_name yourdomain.com;
       
       location / {
           proxy_pass http://localhost:3000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection 'upgrade';
           proxy_set_header Host $host;
           proxy_cache_bypass $http_upgrade;
       }
   }
   
   # Backend API
   server {
       listen 80;
       server_name api.yourdomain.com;
       
       location / {
           proxy_pass http://localhost:8001;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

3. **SSL Certificate (Let's Encrypt)**:
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d yourdomain.com -d api.yourdomain.com
   ```

4. **Update Environment Variables**:
   ```bash
   # backend/.env
   APP_DOMAIN="https://yourdomain.com"
   
   # frontend/.env
   REACT_APP_BACKEND_URL="https://api.yourdomain.com"
   ```

5. **Restart Services**:
   ```bash
   docker-compose down
   docker-compose up -d
   ```

---

## 🔐 İlk Kurulum Sonrası Adımlar

### 1. Admin Hesabı Oluşturun
- `http://yourdomain.com` adresine gidin
- "Kayıt Ol" butonuna tıklayın
- E-posta, şifre ve workspace adı girin
- İlk kayıt olan kullanıcı otomatik **superadmin** olur

### 2. Platform Entegrasyonları Kurun

**Admin Panel → Platform Entegrasyonları**

#### X (Twitter) Kurulumu:
1. [Twitter Developer Portal](https://developer.twitter.com/en/portal/dashboard)'a gidin
2. Yeni App oluşturun
3. OAuth 2.0 settings:
   - Client ID ve Client Secret alın
   - Callback URL: `https://yourdomain.com/oauth/x/callback`
   - Scopes: `tweet.read`, `tweet.write`, `users.read`, `offline.access`
4. SignalForge Admin Panel'de:
   - X kartına tıklayın
   - Client ID ve Client Secret girin
   - OAuth version: 2.0 seçin
   - Scopes'ları seçin
   - "Kaydet" ve "Test Bağlantısı" yapın
   - Aktif edin

#### Instagram Kurulumu:
1. [Meta for Developers](https://developers.facebook.com/) → App oluşturun
2. Instagram Basic Display API veya Instagram Graph API ekleyin
3. OAuth settings yapın, callback URL: `https://yourdomain.com/oauth/instagram/callback`
4. Access token alın
5. SignalForge Admin Panel'den yapılandırın

#### TikTok Kurulumu:
1. [TikTok for Developers](https://developers.tiktok.com/) → App oluşturun
2. Content Posting API erişimi isteyin
3. Client Key ve Client Secret alın
4. Redirect URI: `https://yourdomain.com/oauth/tiktok/callback`
5. SignalForge Admin Panel'den yapılandırın

#### Facebook Kurulumu:
1. Meta for Developers'da Facebook Login ve Pages API ekleyin
2. OAuth callback: `https://yourdomain.com/oauth/facebook/callback`
3. Page access token alın
4. SignalForge Admin Panel'den yapılandırın

### 3. AI Provider Kurulumu

**Admin Panel → AI Provider Yönetimi**

#### Hosted API Providers:

**OpenAI (GPT-4, DALL-E)**:
- Provider: OpenAI
- Model: `gpt-4o` (yazma) veya `dall-e-3` (görsel)
- API Key: [OpenAI Platform](https://platform.openai.com/api-keys)'dan alın

**Google Gemini / Nano Banana**:
- Provider: Google
- Model: `gemini-2.0-flash-exp` (yazma) veya `imagen-3.0-generate-001` (görsel)
- API Key: [Google AI Studio](https://makersuite.google.com/app/apikey)'dan alın

**Anthropic Claude**:
- Provider: Anthropic
- Model: `claude-3-5-sonnet-20241022`
- API Key: [Anthropic Console](https://console.anthropic.com/)'dan alın

**Emergent LLM Key** (Opsiyonel):
- Universal key for OpenAI, Gemini, Claude
- [Emergent Profile](https://emergent.ai/profile/api-keys)'den alın
- Backend `.env` dosyasına ekleyin: `EMERGENT_LLM_KEY=sk-emergent-...`

#### Self-Hosted Providers:

**Ollama (Local LLM)**:
1. Ollama kurun: `curl -fsSL https://ollama.ai/install.sh | sh`
2. Model indirin: `ollama pull llama3.2`
3. SignalForge Admin Panel:
   - Provider: Ollama
   - API Base URL: `http://localhost:11434` (veya sunucu IP'si)
   - Model: `llama3.2`
   - API Key: (boş bırakın)

**vLLM (High-performance LLM serving)**:
1. vLLM sunucunuzu başlatın
2. SignalForge Admin Panel:
   - Provider: vLLM
   - API Base URL: `http://your-vllm-server:8000`
   - Model: model adınız
   - API Key: gerekirse girin

**ComfyUI (Image generation)**:
1. ComfyUI kurulumunuzu hazırlayın
2. API endpoint'i yapılandırın
3. SignalForge'dan bağlayın

### 4. Haber Kaynaklarını Ekleyin
1. **Kaynaklar** sayfasına gidin
2. RSS feed URL'leri ekleyin
3. Toplama aralığını ayarlayın (örn: 15 dakika)
4. "İçerik Topla" butonuna tıklayarak test edin

### 5. Marka ve Hesap Bağlayın
1. **Markalar** sayfasından marka profili oluşturun
2. Bağlı hesap ekleyin (X, Instagram, TikTok, Facebook)
3. Platform OAuth akışını tamamlayın

---

## 🔄 Güncelleme

```bash
# Yeni kodu çekin
git pull

# Container'ları yeniden build edin
docker-compose down
docker-compose up -d --build

# Veritabanı migration (gerekirse)
docker-compose exec backend python migrate.py
```

---

## 🐛 Sorun Giderme

### Backend Başlamıyor
```bash
# Logları kontrol edin
docker-compose logs backend

# MongoDB bağlantısını test edin
docker-compose exec backend python -c "from database import get_db; print('DB OK')"

# Environment variables kontrol
docker-compose exec backend env | grep MONGO_URL
```

### Frontend Build Hatası
```bash
# Node modules temizle
docker-compose exec frontend rm -rf node_modules
docker-compose exec frontend yarn install

# Cache temizle
docker-compose exec frontend yarn cache clean
docker-compose restart frontend
```

### MongoDB Connection Error
```bash
# MongoDB durumunu kontrol edin
docker-compose ps mongodb

# MongoDB loglarını kontrol edin
docker-compose logs mongodb

# MongoDB restart
docker-compose restart mongodb
```

### OAuth Callback Çalışmıyor
1. Platform developer console'da callback URL'i kontrol edin
2. `APP_DOMAIN` environment variable'ı doğru mu kontrol edin
3. HTTPS kullanıyorsanız, SSL certificate'i geçerli mi kontrol edin
4. Browser console'da hata var mı kontrol edin

---

## 📊 Monitoring & Logs

### Container Logları
```bash
# Tüm servisler
docker-compose logs -f

# Sadece backend
docker-compose logs -f backend

# Sadece frontend
docker-compose logs -f frontend

# Son 100 satır
docker-compose logs --tail=100 backend
```

### Database Monitoring
```bash
# MongoDB shell
docker-compose exec mongodb mongosh

# Database stats
use signalforge
db.stats()

# Collection counts
db.users.countDocuments()
db.sources.countDocuments()
db.generated_posts.countDocuments()
```

---

## 🔒 Güvenlik Önerileri

### Production için:
1. ✅ `JWT_SECRET` ve `ENCRYPTION_MASTER_KEY` değiştirin (uzun random string)
2. ✅ CORS ayarlarını kısıtlayın (`CORS_ORIGINS` sadece kendi domain'iniz)
3. ✅ MongoDB authentication aktif edin
4. ✅ HTTPS kullanın (Let's Encrypt)
5. ✅ Firewall kuralları ekleyin (sadece 80, 443 açık)
6. ✅ Düzenli backup alın
7. ✅ Rate limiting ekleyin (Nginx veya FastAPI middleware)
8. ✅ Fail2ban veya benzeri brute-force koruması

---

## 💾 Backup & Restore

### Database Backup
```bash
# Backup oluştur
docker-compose exec mongodb mongodump --db signalforge --out /backup
docker cp signalforge-db:/backup ./backup_$(date +%Y%m%d)

# Otomatik backup (cron)
0 2 * * * docker-compose exec mongodb mongodump --db signalforge --out /backup
```

### Restore
```bash
docker cp ./backup_20250101 signalforge-db:/restore
docker-compose exec mongodb mongorestore --db signalforge /restore/signalforge
```

---

## 🌐 Multi-Installation Support

SignalForge aynı anda birden fazla bağımsız kuruluma hizmet verebilir:

**Senaryo**: 3 farklı müşteriye satış
- Müşteri A → `customer-a.example.com` (kendi VPS'i, kendi DB'si, kendi credentials)
- Müşteri B → `customer-b.example.com` (kendi sunucusu)
- Müşteri C → `localhost:3000` (kendi bilgisayarında)

Her kurulum birbirinden bağımsız çalışır.

---

## 🛠️ Development Mode (Local)

Docker kullanmadan local development:

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python server.py

# Frontend (başka terminal)
cd frontend
yarn install
yarn start
```

---

## 📞 Destek

### Sorun mu yaşıyorsunuz?
1. `docker-compose logs -f` ile logları kontrol edin
2. `INSTALL.md` dokümantasyonunu okuyun
3. GitHub Issues'a sorunuzu açın
4. Community Discord'a katılın

### Feature Request
GitHub Issues → Feature Request template

---

## 📄 Lisans

[Lisans bilgisi buraya eklenecek]

---

## 🎉 Sonraki Adımlar

Kurulum tamamlandıktan sonra:
1. ✅ Admin hesabı oluşturun
2. ✅ Platform entegrasyonlarını yapılandırın (X, Instagram, TikTok, Facebook)
3. ✅ AI provider'ları ekleyin (OpenAI, Gemini, Ollama vs.)
4. ✅ Haber kaynaklarını ekleyin
5. ✅ Marka profili oluşturun
6. ✅ İçerik üretmeye başlayın

**Mutlu yayınlamalar! 🚀**
