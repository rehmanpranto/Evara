# 🚀 QUICKSTART GUIDE

Get Evara up and running in 5 minutes!

## Prerequisites

- Python 3.11+
- Node.js 18+
- Supabase account (free tier works)

## Step 1: Setup Supabase (2 minutes)

1. Go to [supabase.com](https://supabase.com) and create a free account
2. Create a new project (choose a region close to Bangladesh for better latency)
3. Wait for project to provision (takes ~2 minutes)
4. Go to **SQL Editor** → **New Query**
5. Copy and paste the contents of `supabase/migrations/001_initial_schema.sql`
6. Click **Run** to execute the migration
7. Go to **Storage** → Create bucket named `event-images` (set to public)
8. Go to **Settings** → **API** and copy:
   - Project URL
   - `anon` public key
   - `service_role` key (keep this secret!)

## Step 2: Setup Backend (1 minute)

```bash
# Navigate to backend folder
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Mac/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env

# Edit .env with your Supabase credentials
nano .env  # or use your favorite editor
```

Update these in `.env`:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
JWT_SECRET_KEY=change-this-to-random-secret
```

## Step 3: Setup Frontend (1 minute)

```bash
# Open new terminal, navigate to frontend
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.local.example .env.local

# Edit .env.local
nano .env.local
```

Update these in `.env.local`:
```env
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

## Step 4: Run the Application (30 seconds)

Terminal 1 (Backend):
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

## Step 5: Test It! (30 seconds)

1. Open http://localhost:3000 in your browser
2. Click "Sign Up" and create an account
3. Browse the homepage
4. Try creating an event (you'll need to upgrade to organizer first)

## 🎉 You're Done!

Your local Evara instance is running!

## Next Steps

### Create Your First Event

1. Go to database (Supabase Table Editor)
2. Find `profiles` table
3. Edit your user and change `role` from `user` to `organizer`
4. Refresh the app
5. Click "Create Event"

### Test Payment Flow (Sandbox)

The app is configured to use bKash/Nagad sandbox by default:

1. Create an event with a price
2. Try to purchase a ticket
3. Use sandbox credentials for testing

### Explore API

Visit http://localhost:8000/docs for interactive API documentation

## Common Issues

### "Connection refused" error
- Make sure backend is running on port 8000
- Check if `.env` files are configured correctly

### "Invalid API key" error
- Verify Supabase keys in both `.env` files
- Make sure you copied the correct keys (anon vs service_role)

### Database errors
- Re-run the SQL migration in Supabase SQL Editor
- Check if all tables were created

### Port already in use
- Backend: `uvicorn app.main:app --reload --port 8001`
- Frontend: Update `NEXT_PUBLIC_API_URL` to match

## Need Help?

- Check `DEPLOYMENT.md` for production setup
- Check `API.md` for API documentation
- Check `README.md` for full documentation

## Quick Commands

```bash
# Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Frontend
cd frontend
npm run dev

# Run both with Docker
docker-compose up --build
```

---

Happy event organizing! 🎉
