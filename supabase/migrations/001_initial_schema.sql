-- =====================================================
-- EVARA - Event Organizing Platform Database Schema
-- For Supabase (PostgreSQL)
-- =====================================================

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =====================================================
-- ENUMS
-- =====================================================

CREATE TYPE user_role AS ENUM ('user', 'organizer', 'admin');
CREATE TYPE event_type AS ENUM ('Music', 'Tech', 'Business', 'Sports', 'Education', 'Art', 'Food', 'Networking', 'Other');
CREATE TYPE event_status AS ENUM ('draft', 'published', 'cancelled', 'completed');
CREATE TYPE ticket_type AS ENUM ('Free', 'Standard', 'VIP');
CREATE TYPE payment_method AS ENUM ('bKash', 'Nagad', 'Rocket');
CREATE TYPE payment_status AS ENUM ('pending', 'completed', 'failed', 'refunded');
CREATE TYPE subscription_plan AS ENUM ('free', 'pro', 'premium');

-- =====================================================
-- TABLES
-- =====================================================

-- Profiles table (extends Supabase auth.users)
CREATE TABLE profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    phone TEXT,
    role user_role DEFAULT 'user',
    avatar_url TEXT,
    bio TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Events table
CREATE TABLE events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organizer_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    event_type event_type NOT NULL,
    date_time TIMESTAMPTZ NOT NULL,
    end_datetime TIMESTAMPTZ,
    location TEXT NOT NULL,
    location_lat DECIMAL(10, 8),
    location_lng DECIMAL(11, 8),
    is_online BOOLEAN DEFAULT FALSE,
    online_url TEXT,
    price DECIMAL(10, 2) DEFAULT 0,
    currency TEXT DEFAULT 'BDT',
    capacity INTEGER NOT NULL DEFAULT 100,
    tickets_sold INTEGER DEFAULT 0,
    status event_status DEFAULT 'draft',
    is_promoted BOOLEAN DEFAULT FALSE,
    image_url TEXT,
    tags TEXT[] DEFAULT '{}',
    views INTEGER DEFAULT 0,
    saves INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tickets table
CREATE TABLE tickets (
    id TEXT PRIMARY KEY,
    event_id UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    ticket_type ticket_type NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    total_price DECIMAL(10, 2) NOT NULL,
    payment_status payment_status DEFAULT 'pending',
    payment_method payment_method,
    qr_code TEXT UNIQUE NOT NULL,
    attendee_name TEXT,
    attendee_email TEXT,
    attendee_phone TEXT,
    is_checked_in BOOLEAN DEFAULT FALSE,
    checked_in_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Payments table
CREATE TABLE payments (
    id TEXT PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    amount DECIMAL(10, 2) NOT NULL,
    commission DECIMAL(10, 2) DEFAULT 0,
    net_amount DECIMAL(10, 2) NOT NULL,
    payment_method payment_method NOT NULL,
    transaction_id TEXT,
    status payment_status DEFAULT 'pending',
    event_id UUID REFERENCES events(id) ON DELETE SET NULL,
    ticket_id TEXT REFERENCES tickets(id) ON DELETE SET NULL,
    invoice_id TEXT UNIQUE,
    gateway_response JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Subscriptions table
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    plan subscription_plan NOT NULL,
    status TEXT DEFAULT 'active',
    start_date TIMESTAMPTZ DEFAULT NOW(),
    end_date TIMESTAMPTZ,
    payment_method payment_method,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Saved Events (Wishlist) table
CREATE TABLE saved_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    event_id UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, event_id)
);

-- Reviews table
CREATE TABLE reviews (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_id UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(event_id, user_id)
);

-- Notifications table
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    type TEXT DEFAULT 'info',
    is_read BOOLEAN DEFAULT FALSE,
    related_event_id UUID REFERENCES events(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- INDEXES
-- =====================================================

CREATE INDEX idx_events_organizer ON events(organizer_id);
CREATE INDEX idx_events_status ON events(status);
CREATE INDEX idx_events_date_time ON events(date_time);
CREATE INDEX idx_events_type ON events(event_type);
CREATE INDEX idx_events_location ON events(location_lat, location_lng);
CREATE INDEX idx_events_promoted ON events(is_promoted, date_time);

CREATE INDEX idx_tickets_event ON tickets(event_id);
CREATE INDEX idx_tickets_user ON tickets(user_id);
CREATE INDEX idx_tickets_qr ON tickets(qr_code);
CREATE INDEX idx_tickets_payment_status ON tickets(payment_status);

CREATE INDEX idx_payments_user ON payments(user_id);
CREATE INDEX idx_payments_event ON payments(event_id);
CREATE INDEX idx_payments_status ON payments(status);

CREATE INDEX idx_saved_events_user ON saved_events(user_id);
CREATE INDEX idx_saved_events_event ON saved_events(event_id);

CREATE INDEX idx_reviews_event ON reviews(event_id);
CREATE INDEX idx_reviews_user ON reviews(user_id);

CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_read ON notifications(is_read);

-- =====================================================
-- FUNCTIONS
-- =====================================================

-- Function to get trending events
CREATE OR REPLACE FUNCTION get_trending_events(p_limit INTEGER DEFAULT 10)
RETURNS TABLE (
    id UUID,
    title TEXT,
    description TEXT,
    event_type event_type,
    date_time TIMESTAMPTZ,
    location TEXT,
    price DECIMAL,
    image_url TEXT,
    organizer_id UUID,
    tickets_sold INTEGER,
    is_promoted BOOLEAN
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        e.id,
        e.title,
        e.description,
        e.event_type,
        e.date_time,
        e.location,
        e.price,
        e.image_url,
        e.organizer_id,
        e.tickets_sold,
        e.is_promoted
    FROM events e
    WHERE e.status = 'published'
    AND e.date_time > NOW()
    ORDER BY e.is_promoted DESC, e.tickets_sold DESC, e.views DESC
    LIMIT p_limit;
END;
$$ LANGUAGE plpgsql;

-- Function to get nearby events (using Haversine formula)
CREATE OR REPLACE FUNCTION get_nearby_events(
    p_lat DECIMAL,
    p_lng DECIMAL,
    p_radius DECIMAL DEFAULT 10,
    p_limit INTEGER DEFAULT 10
)
RETURNS TABLE (
    id UUID,
    title TEXT,
    description TEXT,
    event_type event_type,
    date_time TIMESTAMPTZ,
    location TEXT,
    location_lat DECIMAL,
    location_lng DECIMAL,
    price DECIMAL,
    image_url TEXT,
    organizer_id UUID,
    distance DECIMAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        e.id,
        e.title,
        e.description,
        e.event_type,
        e.date_time,
        e.location,
        e.location_lat,
        e.location_lng,
        e.price,
        e.image_url,
        e.organizer_id,
        (6371 * acos(
            cos(radians(p_lat)) * 
            cos(radians(e.location_lat::float8)) * 
            cos(radians(e.location_lng::float8) - radians(p_lng::float8)) + 
            sin(radians(p_lat)) * 
            sin(radians(e.location_lat::float8))
        ))::DECIMAL(10,2) AS distance
    FROM events e
    WHERE e.status = 'published'
    AND e.date_time > NOW()
    AND e.location_lat IS NOT NULL
    AND e.location_lng IS NOT NULL
    HAVING distance <= p_radius
    ORDER BY distance ASC
    LIMIT p_limit;
END;
$$ LANGUAGE plpgsql;

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- TRIGGERS
-- =====================================================

CREATE TRIGGER update_profiles_updated_at
    BEFORE UPDATE ON profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_events_updated_at
    BEFORE UPDATE ON events
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_payments_updated_at
    BEFORE UPDATE ON payments
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- ROW LEVEL SECURITY (RLS)
-- =====================================================

-- Enable RLS on all tables
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE events ENABLE ROW LEVEL SECURITY;
ALTER TABLE tickets ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE saved_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;

-- Profiles policies
CREATE POLICY "Public profiles are viewable by everyone"
    ON profiles FOR SELECT
    USING (true);

CREATE POLICY "Users can update own profile"
    ON profiles FOR UPDATE
    USING (auth.uid() = id);

-- Events policies
CREATE POLICY "Published events are viewable by everyone"
    ON events FOR SELECT
    USING (status = 'published' OR auth.uid() = organizer_id OR EXISTS (
        SELECT 1 FROM profiles WHERE id = auth.uid() AND role = 'admin'
    ));

CREATE POLICY "Organizers can create events"
    ON events FOR INSERT
    WITH CHECK (auth.uid() = organizer_id AND EXISTS (
        SELECT 1 FROM profiles WHERE id = auth.uid() AND role IN ('organizer', 'admin')
    ));

CREATE POLICY "Organizers can update own events"
    ON events FOR UPDATE
    USING (auth.uid() = organizer_id OR EXISTS (
        SELECT 1 FROM profiles WHERE id = auth.uid() AND role = 'admin'
    ));

CREATE POLICY "Organizers can delete own events"
    ON events FOR DELETE
    USING (auth.uid() = organizer_id OR EXISTS (
        SELECT 1 FROM profiles WHERE id = auth.uid() AND role = 'admin'
    ));

-- Tickets policies
CREATE POLICY "Users can view own tickets"
    ON tickets FOR SELECT
    USING (auth.uid() = user_id OR EXISTS (
        SELECT 1 FROM events e JOIN profiles p ON e.organizer_id = p.id 
        WHERE e.id = tickets.event_id AND p.id = auth.uid()
    ) OR EXISTS (
        SELECT 1 FROM profiles WHERE id = auth.uid() AND role = 'admin'
    ));

CREATE POLICY "Users can create own tickets"
    ON tickets FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- Payments policies
CREATE POLICY "Users can view own payments"
    ON payments FOR SELECT
    USING (auth.uid() = user_id OR EXISTS (
        SELECT 1 FROM profiles WHERE id = auth.uid() AND role = 'admin'
    ));

CREATE POLICY "Users can create own payments"
    ON payments FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- Saved events policies
CREATE POLICY "Users can view own saved events"
    ON saved_events FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can save events"
    ON saved_events FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can unsave events"
    ON saved_events FOR DELETE
    USING (auth.uid() = user_id);

-- Reviews policies
CREATE POLICY "Reviews are viewable by everyone"
    ON reviews FOR SELECT
    USING (true);

CREATE POLICY "Users can create reviews"
    ON reviews FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- Notifications policies
CREATE POLICY "Users can view own notifications"
    ON notifications FOR SELECT
    USING (auth.uid() = user_id);

-- =====================================================
-- INITIAL DATA
-- =====================================================

-- Insert a default admin user (update with actual UUID after creating in Supabase Auth)
-- This is just a placeholder - create admin through Supabase dashboard
INSERT INTO profiles (id, email, name, role) VALUES 
    ('00000000-0000-0000-0000-000000000001', 'admin@evara.com', 'Admin', 'admin')
ON CONFLICT (id) DO NOTHING;
