# DEPLOYMENT GUIDE

## Prerequisites

1. **Supabase Account** - Create at [supabase.com](https://supabase.com)
2. **Payment Gateway Accounts** - bKash, Nagad, Rocket merchant accounts (for production)
3. **Domain Name** (optional for production)

## Local Development Setup

### 1. Clone and Setup

```bash
cd Evara

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Supabase credentials

# Frontend setup
cd ../frontend
npm install
cp .env.local.example .env.local
# Edit .env.local with your Supabase credentials
```

### 2. Supabase Setup

1. Create a new project at [supabase.com](https://supabase.com)
2. Go to SQL Editor and run the migration file:
   ```bash
   # Copy the contents of supabase/migrations/001_initial_schema.sql
   # and paste into Supabase SQL Editor
   ```
3. Enable Email Authentication:
   - Go to Authentication → Providers
   - Enable Email provider
   - Configure email templates

4. Create Storage Bucket:
   - Go to Storage
   - Create new bucket: `event-images`
   - Set to public

5. Get your credentials:
   - Settings → API
   - Copy `Project URL` and `anon public` key
   - Copy `service_role` key (keep secret!)

### 3. Run Locally

```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend
npm run dev
```

Visit http://localhost:3000

## Docker Deployment

### Using Docker Compose

```bash
# Copy and edit environment file
cp .env.docker .env

# Build and run
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

Access:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Production Deployment

### Backend (AWS/DigitalOcean)

1. **Create a VM instance** (Ubuntu 22.04 recommended)

2. **Install Docker**:
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo usermod -aG docker $USER
   ```

3. **Deploy**:
   ```bash
   # Clone repository
   git clone <your-repo>
   cd Evara
   
   # Create .env file
   cp .env.docker .env
   # Edit with production values
   
   # Run with Docker Compose
   docker-compose up -d --build
   ```

4. **Setup Nginx as Reverse Proxy**:
   ```bash
   sudo apt install nginx
   sudo nano /etc/nginx/sites-available/evara
   ```
   
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:3000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
       
       location /api {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

5. **Setup SSL with Let's Encrypt**:
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

### Frontend (Vercel)

1. **Push code to GitHub**

2. **Connect to Vercel**:
   - Go to [vercel.com](https://vercel.com)
   - Import your GitHub repository
   - Set environment variables:
     - `NEXT_PUBLIC_SUPABASE_URL`
     - `NEXT_PUBLIC_SUPABASE_ANON_KEY`
     - `NEXT_PUBLIC_API_URL`

3. **Deploy**
   - Vercel will automatically build and deploy
   - Custom domain can be added in settings

### Database (Supabase)

1. **Production Project**:
   - Create separate project for production
   - Enable Point-in-Time Recovery
   - Set up daily backups

2. **Migration**:
   ```bash
   # Run migrations in Supabase SQL Editor
   # supabase/migrations/001_initial_schema.sql
   ```

3. **Security**:
   - Review RLS policies
   - Enable 2FA for team members
   - Rotate API keys periodically

## Payment Gateway Setup

### bKash

1. **Sandbox Testing**:
   - Already configured in code
   - Use test credentials from bKash developer portal

2. **Production**:
   - Apply for bKash merchant account
   - Get API credentials
   - Update `.env` with production URLs and keys
   - Change `BKASH_BASE_URL` to production endpoint

### Nagad

1. **Sandbox Testing**:
   - Use sandbox credentials
   - Test payment flow thoroughly

2. **Production**:
   - Register for Nagad merchant account
   - Get production API keys
   - Update configuration

### Rocket

1. Follow similar process as bKash/Nagad
2. Contact Dutch-Bangla Bank for API documentation

## Monitoring & Maintenance

### Logging

- Backend logs: `docker-compose logs -f backend`
- Frontend logs: `docker-compose logs -f frontend`

### Backups

- Supabase handles database backups automatically
- Export critical data regularly

### Updates

```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose up -d --build
```

### Health Checks

- API Health: http://your-domain.com/api/v1/health
- Monitor Supabase dashboard
- Set up uptime monitoring (UptimeRobot, Pingdom)

## Scaling

### Horizontal Scaling

1. **Backend**:
   - Run multiple instances behind load balancer
   - Use Redis for session management
   - Configure database connection pooling

2. **Frontend**:
   - Vercel auto-scales
   - Enable CDN for static assets

3. **Database**:
   - Supabase auto-scales
   - Consider read replicas for high traffic

### Performance Optimization

1. Enable caching (Redis)
2. Use CDN for images
3. Optimize database queries
4. Implement lazy loading
5. Minimize bundle size

## Security Checklist

- [ ] Enable 2FA for all admin accounts
- [ ] Rotate API keys regularly
- [ ] Setup HTTPS (SSL certificates)
- [ ] Configure CORS properly
- [ ] Enable rate limiting
- [ ] Setup input validation
- [ ] Review RLS policies
- [ ] Enable DDoS protection
- [ ] Regular security audits
- [ ] Keep dependencies updated

## Support

For issues and questions:
- GitHub Issues
- Email: support@evara.com
- Documentation: /docs
