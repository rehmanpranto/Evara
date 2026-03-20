# 🎉 Evara - Event Organizing Platform for Bangladesh

A scalable, production-ready event organizing platform designed specifically for the Bangladeshi market. Built with FastAPI, Next.js, and Supabase.

![Evara Banner](https://via.placeholder.com/1200x400/0ea5e9/ffffff?text=Evara+Events+Platform)

## 🚀 Quick Links

- [**Quick Start Guide**](QUICKSTART.md) - Get running in 5 minutes
- [**API Documentation**](API.md) - Complete API reference
- [**Deployment Guide**](DEPLOYMENT.md) - Production deployment
- [**Bangladesh Features**](BANGLADESH_FEATURES.md) - Local market features

## ✨ Features

### For Attendees
- 🔍 **Smart Discovery** - Find events by category, location, date, and price
- 🎫 **Easy Booking** - Purchase tickets in seconds with local payment methods
- 📱 **Digital Tickets** - QR code-based tickets with offline support
- 💾 **Wishlist** - Save events you're interested in
- 🔔 **Reminders** - Never miss an event with smart notifications
- ⭐ **Reviews** - Rate and review events you attended

### For Organizers
- 📝 **Event Creation** - Create events in under 2 minutes
- 🎨 **Custom Branding** - Upload images, customize event pages
- 💰 **Ticket Pricing** - Multiple tiers (Free, Standard, VIP)
- 📊 **Analytics Dashboard** - Track sales, attendance, revenue
- 🎯 **Promotion Tools** - Boost visibility with paid promotions
- ✅ **Check-in System** - QR code scanner for fast entry
- 💸 **Payouts** - Direct bank/mobile wallet transfers

### Platform Features
- 🇧🇩 **Local Payments** - bKash, Nagad, Rocket integration
- 🔐 **Secure Auth** - Supabase authentication with 2FA support
- 📱 **Mobile-First** - Optimized for Bangladesh's mobile users
- 🌙 **Dark Mode** - Easy on the eyes, saves battery
- 🌍 **Multi-language** - English + Bengali (coming soon)
- ⚡ **Fast Performance** - Optimized for low-bandwidth connections

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Supabase** - PostgreSQL database, Auth, Storage, Real-time
- **Python 3.11+** - Latest Python features
- **Pydantic** - Data validation
- **HTTPX** - Async HTTP client

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling
- **Zustand** - State management
- **Axios** - HTTP client
- **Lucide Icons** - Beautiful icons

### Infrastructure
- **Docker** - Containerization
- **Supabase** - Managed PostgreSQL
- **Vercel** - Frontend hosting
- **AWS/DigitalOcean** - Backend hosting

## 📁 Project Structure

```
Evara/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── api/               # API routes
│   │   │   ├── auth.py        # Authentication endpoints
│   │   │   ├── events.py      # Event CRUD operations
│   │   │   ├── tickets.py     # Ticket management
│   │   │   └── payments.py    # Payment processing
│   │   ├── core/              # Core configuration
│   │   │   ├── config.py      # App settings
│   │   │   ├── security.py    # Auth & security
│   │   │   └── database.py    # Database client
│   │   ├── models/            # Pydantic models
│   │   │   └── schemas.py     # Request/Response schemas
│   │   ├── services/          # Business logic
│   │   │   ├── supabase_service.py
│   │   │   ├── payment_service.py
│   │   │   └── ticket_service.py
│   │   └── main.py            # Application entry point
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile            # Backend container
│   └── .env.example          # Environment template
│
├── frontend/                  # Next.js frontend
│   ├── app/                  # App Router pages
│   │   ├── page.tsx          # Homepage
│   │   ├── login/page.tsx    # Login page
│   │   ├── signup/page.tsx   # Signup page
│   │   ├── create-event/     # Event creation
│   │   └── events/           # Event pages
│   ├── components/           # Reusable components
│   │   ├── layout/           # Header, Footer
│   │   ├── events/           # Event cards, filters
│   │   └── ui/               # UI primitives
│   ├── lib/                  # Utilities
│   │   ├── client.ts         # API client
│   │   ├── types.ts          # TypeScript types
│   │   ├── store.ts          # State management
│   │   └── utils.ts          # Helper functions
│   ├── package.json
│   ├── Dockerfile
│   └── .env.local.example
│
├── supabase/
│   └── migrations/
│       └── 001_initial_schema.sql  # Database schema
│
├── docker-compose.yml        # Docker orchestration
├── README.md                 # This file
├── QUICKSTART.md            # Quick start guide
├── API.md                   # API documentation
├── DEPLOYMENT.md            # Deployment guide
└── BANGLADESH_FEATURES.md   # Bangladesh-specific features
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Supabase account (free)

### 1. Setup Supabase (2 minutes)
1. Create project at [supabase.com](https://supabase.com)
2. Run SQL from `supabase/migrations/001_initial_schema.sql`
3. Create storage bucket: `event-images`
4. Copy API keys from Settings → API

### 2. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Supabase credentials
uvicorn app.main:app --reload
```

### 3. Frontend Setup
```bash
cd frontend
npm install
cp .env.local.example .env.local
# Edit .env.local with your Supabase credentials
npm run dev
```

### 4. Open Application
Visit http://localhost:3000

📖 **Full instructions**: [QUICKSTART.md](QUICKSTART.md)

## 💰 Monetization

### Commission Structure
- **Free Plan**: 10% commission per ticket
- **Pro Plan** (৳999/month): 5% commission + analytics
- **Premium Plan** (৳2499/month): 0% commission + featured placement

### Revenue Streams
1. Ticket sales commission (5-10%)
2. Paid event promotions
3. Subscription plans for organizers
4. Featured listings
5. Premium analytics

## 🇧🇩 Bangladesh-Specific Features

### Payment Methods
- ✅ **bKash** - Full integration (sandbox + production)
- ✅ **Nagad** - Push payment support
- ✅ **Rocket** - DBBL integration
- 🔜 Card payments (SSLCommerz)

### Local Optimizations
- Mobile-first design (97% mobile users)
- Low-bandwidth optimization
- Bengali language support (coming soon)
- Local timezone (Asia/Dhaka)
- BDT currency primary

### Popular Categories
- 🎵 Music & Concerts
- 💻 Tech Conferences
- 📚 Educational Workshops
- ⚽ Sports Events
- 🎨 Art & Culture
- 🍔 Food Festivals

## 🔐 Security

- ✅ Supabase Authentication
- ✅ Row Level Security (RLS)
- ✅ JWT token validation
- ✅ Payment verification
- ✅ Input validation
- ✅ Rate limiting
- ✅ CORS protection
- ✅ HTTPS enforcement

## 📊 Database Schema

### Core Tables
- **profiles** - User profiles with roles
- **events** - Event listings
- **tickets** - Ticket records with QR codes
- **payments** - Payment transactions
- **subscriptions** - Organizer subscriptions
- **saved_events** - User wishlists
- **reviews** - Event reviews
- **notifications** - User notifications

### Key Features
- Row Level Security (RLS) enabled
- Automatic triggers for updated_at
- Full-text search support
- Geospatial queries for nearby events
- Optimized indexes

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

### API Testing
Visit http://localhost:8000/docs for interactive Swagger UI

## 📦 Deployment

### Docker Deployment
```bash
docker-compose up --build
```

### Production Deployment
See [DEPLOYMENT.md](DEPLOYMENT.md) for:
- AWS/DigitalOcean setup
- Vercel deployment
- Supabase production config
- Payment gateway setup
- SSL certificates
- Nginx configuration

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

MIT License - see LICENSE file for details

## 👥 Team

Built with ❤️ for Bangladesh

## 📞 Support

- **Email**: support@evara.com
- **Phone**: +880 1234-567890
- **Address**: Dhaka, Bangladesh

## 🎯 Roadmap

### Q2 2024
- [ ] Bengali language support
- [ ] iOS/Android mobile apps
- [ ] Advanced analytics dashboard
- [ ] Email notifications
- [ ] SMS reminders

### Q3 2024
- [ ] Social media integration
- [ ] Referral program
- [ ] Corporate event tools
- [ ] Virtual event support
- [ ] Waitlist management

### Q4 2024
- [ ] AI-powered recommendations
- [ ] Dynamic pricing
- [ ] Multi-day event passes
- [ ] Group bookings
- [ ] API for third-party integrations

## 📈 Growth Metrics

### Target (Year 1)
- 10,000 registered users
- 500 events/month
- 50,000 tickets sold
- ৳50 lakh GMV

### Target (Year 2)
- 50,000 registered users
- 2,000 events/month
- 200,000 tickets sold
- ৳200 lakh GMV

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/)
- [Next.js](https://nextjs.org/)
- [Supabase](https://supabase.com/)
- [Tailwind CSS](https://tailwindcss.com/)
- [bKash](https://www.bkash.com/)
- [Nagad](https://www.nagad.com.bd/)

---

**Ready to organize amazing events? Get started with [QUICKSTART.md](QUICKSTART.md)!** 🚀
