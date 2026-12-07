-- Run this in your Supabase SQL Editor to create the Proof tables
CREATE TABLE IF NOT EXISTS startups (
    id BIGINT PRIMARY KEY,
    name TEXT NOT NULL,
    domain TEXT NOT NULL,
    sector TEXT NOT NULL,
    stage TEXT NOT NULL,
    city TEXT NOT NULL,
    description TEXT NOT NULL,
    why_work_here TEXT NOT NULL,
    source_url TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS founders (
    id BIGINT PRIMARY KEY,
    startup_id BIGINT NOT NULL REFERENCES startups(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    college TEXT NOT NULL,
    past_companies JSONB NOT NULL DEFAULT '[]'::jsonb,
    skills TEXT NOT NULL DEFAULT '',
    bio TEXT NOT NULL DEFAULT '',
    source_url TEXT NOT NULL,
    email TEXT DEFAULT '',
    email_status TEXT NOT NULL DEFAULT 'unverified'
        CHECK (email_status IN ('confirmed', 'likely', 'unverified')),
    email_source TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS user_profile (
    id BIGINT PRIMARY KEY,
    education JSONB NOT NULL DEFAULT '[]'::jsonb,
    companies JSONB NOT NULL DEFAULT '[]'::jsonb,
    skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    interests JSONB NOT NULL DEFAULT '[]'::jsonb,
    raw_cv_text TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS matches (
    user_id BIGINT NOT NULL REFERENCES user_profile(id) ON DELETE CASCADE,
    founder_id BIGINT NOT NULL REFERENCES founders(id) ON DELETE CASCADE,
    score DOUBLE PRECISION NOT NULL,
    reasons JSONB NOT NULL DEFAULT '[]'::jsonb,
    PRIMARY KEY (user_id, founder_id)
);

CREATE TABLE IF NOT EXISTS outreach (
    id BIGSERIAL PRIMARY KEY,
    founder_id BIGINT NOT NULL REFERENCES founders(id) ON DELETE CASCADE,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'drafted'
        CHECK (status IN ('drafted', 'sent', 'replied', 'followup')),
    sent_at TIMESTAMPTZ DEFAULT NULL,
    notes TEXT DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_founders_startup_id ON founders(startup_id);
CREATE INDEX IF NOT EXISTS idx_founders_email_status ON founders(email_status);
CREATE INDEX IF NOT EXISTS idx_outreach_founder_id ON outreach(founder_id);

GRANT ALL ON ALL TABLES IN SCHEMA public TO service_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO service_role;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO anon, authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated;
