#!/bin/bash

# SignalForge AI News Engine - Setup Script
# Self-hosted installation helper

set -e

echo "🚀 SignalForge AI News Engine - Kurulum Başlatılıyor..."
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
    echo "⚠️  Uyarı: Root olarak çalıştırılıyor"
fi

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker bulunamadı. Lütfen önce Docker'ı kurun:"
    echo "   https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose bulunamadı. Lütfen Docker Compose'u kurun:"
    echo "   https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker ve Docker Compose bulundu"
echo ""

# Check if .env exists
if [ ! -f backend/.env ]; then
    echo "📝 Backend .env dosyası oluşturuluyor..."
    
    # Generate secrets
    JWT_SECRET=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    ENCRYPTION_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    
    cat > backend/.env << EOF
MONGO_URL="mongodb://mongodb:27017"
DB_NAME="signalforge"
CORS_ORIGINS="*"
JWT_SECRET="$JWT_SECRET"
JWT_ALGORITHM="HS256"
JWT_EXPIRATION_HOURS=720
TIMEZONE="Europe/Istanbul"
ENCRYPTION_MASTER_KEY="$ENCRYPTION_KEY"
APP_DOMAIN="http://localhost:3000"
APP_NAME="SignalForge AI News Engine"
EMERGENT_LLM_KEY=""
EOF
    
    echo "✅ Backend .env oluşturuldu"
else
    echo "✅ Backend .env zaten mevcut"
fi

if [ ! -f frontend/.env ]; then
    echo "📝 Frontend .env dosyası oluşturuluyor..."
    
    cat > frontend/.env << EOF
REACT_APP_BACKEND_URL=http://localhost:8001
EOF
    
    echo "✅ Frontend .env oluşturuldu"
else
    echo "✅ Frontend .env zaten mevcut"
fi

echo ""
echo "🐳 Docker container'ları başlatılıyor..."
echo ""

# Start Docker services
docker-compose up -d

echo ""
echo "⏳ Servislerin başlaması bekleniyor (30 saniye)..."
sleep 30

# Check services
echo ""
echo "🔍 Servis durumu kontrol ediliyor..."

if curl -s http://localhost:8001/api/health > /dev/null; then
    echo "✅ Backend çalışıyor (http://localhost:8001)"
else
    echo "⚠️  Backend henüz hazır değil. Logları kontrol edin: docker-compose logs backend"
fi

if curl -s http://localhost:3000 > /dev/null; then
    echo "✅ Frontend çalışıyor (http://localhost:3000)"
else
    echo "⚠️  Frontend henüz hazır değil. Logları kontrol edin: docker-compose logs frontend"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ SignalForge kurulumu tamamlandı!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📍 Uygulamaya erişin: http://localhost:3000"
echo "📍 API Docs: http://localhost:8001/docs"
echo ""
echo "👤 İlk admin hesabı oluşturmak için kayıt olun"
echo ""
echo "📖 Sonraki adımlar:"
echo "   1. Tarayıcıda http://localhost:3000 adresine gidin"
echo "   2. Yeni hesap oluşturun (ilk hesap otomatik admin olur)"
echo "   3. Admin Panel > Platform Entegrasyonları'ndan sosyal medya hesaplarınızı bağlayın"
echo "   4. Admin Panel > AI Provider'dan yapay zeka modellerinizi ekleyin"
echo "   5. Haber kaynaklarınızı ekleyin ve içerik üretmeye başlayın"
echo ""
echo "🛠️  Faydalı komutlar:"
echo "   - Logları görüntüle: docker-compose logs -f"
echo "   - Servisleri durdur: docker-compose down"
echo "   - Servisleri yeniden başlat: docker-compose restart"
echo "   - Veritabanını temizle: docker-compose down -v"
echo ""
echo "📚 Detaylı dokümantasyon için INSTALL.md dosyasını okuyun"
echo ""
