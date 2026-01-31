# 🏆 Premium Salon Booking Platform

A production-ready barber/salon booking platform with modern design, featuring customer site and comprehensive admin panel.

## 🚀 Quick Start with Docker

### Prerequisites
- Docker Engine 20.10+
- Docker Compose 2.0+

### Production Mode (Recommended)

Start all services with one command:

```bash
docker compose up --build
```

Services will be available at:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

To run in detached mode:
```bash
docker compose up -d --build
```

To stop services:
```bash
docker compose down
```

To stop and remove volumes (⚠️ deletes all data):
```bash
docker compose down -v
```

### Development Mode (Hot Reload)

For development with live code updates:

```bash
docker compose -f docker-compose.dev.yml up --build
```

This mode provides:
- ✅ Hot reload for backend (uvicorn --reload)
- ✅ Hot reload for frontend (yarn start)
- ✅ Source code mounted as volumes
- ✅ MongoDB port exposed (27017) for local tools

To stop development services:
```bash
docker compose -f docker-compose.dev.yml down
```

## 📦 What's Included

### Services
- **MongoDB**: Persistent database with health checks
- **Backend**: FastAPI with JWT auth, Stripe payments, notifications
- **Frontend**: React with modern UI, i18n (Turkish), booking wizard

### Features
- ✅ Zero double-booking with atomic slot holds
- ✅ Multi-step booking wizard (service → staff → date/time → payment)
- ✅ Admin panel with appointment management
- ✅ Stripe payment integration (test mode)
- ✅ Coupon and loyalty points system
- ✅ ICS calendar integration (download + subscription feed)
- ✅ Email/SMS/WhatsApp notifications (architecture ready)
- ✅ Turkish localization (i18n ready)

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
MONGO_URL=mongodb://mongo:27017
DB_NAME=salon_booking
JWT_SECRET=your-secret-key-change-in-production
STRIPE_API_KEY=sk_test_emergent
TIMEZONE=Europe/Istanbul
```

#### Frontend (.env)
```env
REACT_APP_BACKEND_URL=http://localhost:8000
```

See `.env.example` files in `backend/` and `frontend/` for all available options.

### Default Credentials
- **Admin**: admin@salon.com / admin123
- **Test Coupons**: WELCOME10, SUMMER20, VIP50

## 🧪 Testing the Setup

After starting with Docker:

1. **Check Backend Health**:
   ```bash
   curl http://localhost:8000/api/health
   # Should return: {"ok":true,"status":"healthy"}
   ```

2. **Check Frontend**:
   - Open http://localhost:5173
   - Should see the landing page

3. **Check API Docs**:
   - Open http://localhost:8000/docs
   - Explore all available endpoints

4. **Test Admin Login**:
   - Go to http://localhost:5173/auth
   - Login with: admin@salon.com / admin123
   - Access admin panel

## 🔍 Logs and Debugging

View logs for all services:
```bash
docker compose logs -f
```

View logs for specific service:
```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f mongo
```

Check running containers:
```bash
docker compose ps
```

Execute commands in containers:
```bash
# Backend shell
docker compose exec backend sh

# Frontend shell
docker compose exec frontend sh

# MongoDB shell
docker compose exec mongo mongosh
```

## 🛠️ Local Development (Without Docker)

If you prefer running services locally:

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --reload --port 8000
```

### Frontend
```bash
cd frontend
yarn install
yarn start
```

### MongoDB
```bash
# Using Docker
docker run -d -p 27017:27017 --name salon_mongo mongo:7.0

# Or install MongoDB locally
```

## 📊 Database Management

### Seed Database
```bash
# Inside backend container or locally
python /app/scripts/seed.py
```

This creates:
- 6 sample services (haircuts, beard trim, shave, coloring, treatment)
- 4 staff members with specialties
- 3 active coupons
- Default working hours
- Admin account

### Backup Database
```bash
docker compose exec mongo mongodump --out=/data/backup
docker compose cp mongo:/data/backup ./backup
```

### Restore Database
```bash
docker compose cp ./backup mongo:/data/backup
docker compose exec mongo mongorestore /data/backup
```

## 🏗️ Architecture

```
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│                 │      │                 │      │                 │
│   Frontend      │─────▶│   Backend       │─────▶│   MongoDB       │
│   (React)       │      │   (FastAPI)     │      │                 │
│   Port: 5173    │      │   Port: 8000    │      │   Port: 27017   │
│                 │      │                 │      │                 │
└─────────────────┘      └─────────────────┘      └─────────────────┘
        │                        │
        │                        │
        ▼                        ▼
  Nginx (Prod)           Uvicorn + MongoDB
  SPA Routing            JWT + Stripe + i18n
```

## 📱 Tech Stack

### Frontend
- React 18
- React Router
- TailwindCSS + shadcn/ui
- i18next (Turkish)
- TanStack Query
- Axios

### Backend
- FastAPI (Python 3.11)
- Motor (Async MongoDB)
- JWT Authentication
- Stripe SDK
- Twilio (SMS/WhatsApp)
- APScheduler

### Infrastructure
- Docker & Docker Compose
- MongoDB 7.0
- Nginx (Production)

## 🚨 Troubleshooting

### Port Already in Use
```bash
# Check what's using the port
lsof -i :5173
lsof -i :8000

# Kill the process
kill -9 <PID>
```

### Backend Not Connecting to MongoDB
```bash
# Check if mongo is healthy
docker compose ps

# View mongo logs
docker compose logs mongo

# Restart services
docker compose restart backend
```

### Frontend Can't Reach Backend
- Ensure CORS_ORIGINS includes http://localhost:5173
- Check backend logs: `docker compose logs backend`
- Verify REACT_APP_BACKEND_URL is set correctly

### Database Persistence Issues
```bash
# Check volumes
docker volume ls

# Recreate volumes (⚠️ deletes data)
docker compose down -v
docker compose up --build
```

## 📝 Project Structure

```
salon-booking/
├── backend/
│   ├── server.py              # FastAPI app entry point
│   ├── models.py              # Pydantic models
│   ├── auth.py                # JWT authentication
│   ├── database.py            # MongoDB connection
│   ├── booking_service.py     # Booking logic
│   ├── availability_service.py # Slot calculation
│   ├── payment_service.py     # Stripe integration
│   ├── notification_service.py # Email/SMS/WhatsApp
│   ├── admin_routes.py        # Admin endpoints
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile            # Production image
│   └── Dockerfile.dev        # Development image
├── frontend/
│   ├── src/
│   │   ├── App.js            # Main React app
│   │   ├── pages/            # Page components
│   │   ├── contexts/         # React contexts
│   │   ├── i18n/             # Translations
│   │   └── utils/            # Utilities
│   ├── package.json          # Node dependencies
│   ├── Dockerfile           # Production image
│   ├── Dockerfile.dev       # Development image
│   └── nginx.conf           # Nginx config
├── scripts/
│   └── seed.py              # Database seeding
├── docker-compose.yml        # Production compose
├── docker-compose.dev.yml    # Development compose
└── README.md                # This file
```

## 🔒 Security Notes

⚠️ **Before deploying to production**:

1. Change `JWT_SECRET` to a strong random value
2. Use production Stripe keys (not test keys)
3. Enable HTTPS/TLS
4. Restrict CORS origins to your domain
5. Set up proper firewall rules
6. Use environment-specific configs
7. Enable MongoDB authentication
8. Review all .env files

## 📄 License

© 2025 Salon Booking Platform. All rights reserved.

## 🤝 Support

For issues or questions:
- Check logs: `docker compose logs`
- Review this README
- Check `/app/TURKCE_CEVIRI_RAPORU.md` for Turkish localization status

---

**Made with ❤️ using FastAPI, React, and Docker**
