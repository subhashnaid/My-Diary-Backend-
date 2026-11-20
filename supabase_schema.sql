-- ==============================================================================
-- MyDiary - Supabase PostgreSQL Schema & Security Policies
-- ==============================================================================

-- 1. Enable required extensions
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 2. Create Users Table
CREATE TABLE IF NOT EXISTS public.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

-- Indexes for Users
CREATE INDEX IF NOT EXISTS ix_users_email ON public.users(email);
CREATE INDEX IF NOT EXISTS ix_users_username ON public.users(username);

-- 3. Create Diary Entries Table
CREATE TABLE IF NOT EXISTS public.diary_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    entry_date DATE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

-- Indexes for Diary Entries
CREATE INDEX IF NOT EXISTS ix_diary_entries_user_id ON public.diary_entries(user_id);
CREATE INDEX IF NOT EXISTS ix_diary_entries_entry_date ON public.diary_entries(entry_date);
CREATE INDEX IF NOT EXISTS ix_diary_entries_user_date ON public.diary_entries(user_id, entry_date DESC, created_at DESC);

-- ==============================================================================
-- 4. Row Level Security (RLS) Configuration
-- ==============================================================================
-- Enable RLS on all application tables
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.diary_entries ENABLE ROW LEVEL SECURITY;

-- Note on Backend Architecture:
-- When FastAPI connects using standard connection pool (service_role or database user),
-- user-level authorization is enforced at the application/service layer.
-- The RLS policies below protect against direct client/PostgREST access.

-- RLS Policies for Users Table
CREATE POLICY "Users can read own profile"
    ON public.users
    FOR SELECT
    USING (auth.uid() = id);

CREATE POLICY "Users can update own profile"
    ON public.users
    FOR UPDATE
    USING (auth.uid() = id);

-- RLS Policies for Diary Entries Table
CREATE POLICY "Users can select own diary entries"
    ON public.diary_entries
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own diary entries"
    ON public.diary_entries
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own diary entries"
    ON public.diary_entries
    FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY "Users can delete own diary entries"
    ON public.diary_entries
    FOR DELETE
    USING (auth.uid() = user_id);
