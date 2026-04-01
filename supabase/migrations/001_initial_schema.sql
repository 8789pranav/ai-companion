-- =============================================
-- AI Companion Database Schema for Supabase
-- Run these in Supabase SQL Editor
-- =============================================

-- Enable pgvector extension for memory embeddings
CREATE EXTENSION IF NOT EXISTS vector;

-- =============================================
-- 1. USER PROFILES TABLE
-- =============================================
CREATE TABLE IF NOT EXISTS user_profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT NOT NULL,
    name TEXT NOT NULL,
    companion_name TEXT DEFAULT 'Luna',
    timezone TEXT DEFAULT 'Asia/Kolkata',
    preferences JSONB DEFAULT '{
        "pet_names": ["jaan", "baby"],
        "language": "hinglish",
        "personality_style": "caring_romantic"
    }',
    relationship_started TIMESTAMPTZ DEFAULT NOW(),
    last_active TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

-- Users can only access their own profile
CREATE POLICY "Users can view own profile" ON user_profiles
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON user_profiles
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Users can insert own profile" ON user_profiles
    FOR INSERT WITH CHECK (auth.uid() = id);


-- =============================================
-- 2. CONVERSATIONS TABLE
-- =============================================
CREATE TABLE IF NOT EXISTS conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    title TEXT,
    summary TEXT,
    message_count INTEGER DEFAULT 0,
    last_message_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can manage own conversations" ON conversations
    FOR ALL USING (auth.uid() = user_id);

-- Index for faster queries
CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_last_message ON conversations(last_message_at DESC);


-- =============================================
-- 3. MESSAGES TABLE
-- =============================================
CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    emotion TEXT,
    metadata JSONB DEFAULT '{}',
    tokens_used INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can access messages in own conversations" ON messages
    FOR ALL USING (
        conversation_id IN (
            SELECT id FROM conversations WHERE user_id = auth.uid()
        )
    );

-- Indexes
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);


-- =============================================
-- 4. MEMORIES TABLE (with vector embeddings)
-- =============================================
CREATE TABLE IF NOT EXISTS memories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    memory_type TEXT NOT NULL CHECK (memory_type IN (
        'personal_info', 'preference', 'important_date', 
        'relationship', 'emotional_moment', 'conversation', 'custom'
    )),
    content TEXT NOT NULL,
    embedding vector(1536),  -- OpenAI text-embedding-3-small dimension
    importance FLOAT DEFAULT 0.5 CHECK (importance >= 0 AND importance <= 1),
    metadata JSONB DEFAULT '{}',
    last_accessed TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE memories ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can manage own memories" ON memories
    FOR ALL USING (auth.uid() = user_id);

-- Indexes
CREATE INDEX idx_memories_user_id ON memories(user_id);
CREATE INDEX idx_memories_type ON memories(memory_type);
CREATE INDEX idx_memories_importance ON memories(importance DESC);

-- Create vector similarity search index (IVFFlat for faster search)
CREATE INDEX idx_memories_embedding ON memories 
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);


-- =============================================
-- 5. MOOD HISTORY TABLE
-- =============================================
CREATE TABLE IF NOT EXISTS mood_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    mood TEXT NOT NULL CHECK (mood IN (
        'happy', 'sad', 'stressed', 'tired', 'excited',
        'anxious', 'angry', 'neutral', 'calm', 'energetic'
    )),
    context TEXT,
    recorded_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE mood_history ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can manage own mood history" ON mood_history
    FOR ALL USING (auth.uid() = user_id);

-- Indexes
CREATE INDEX idx_mood_history_user_id ON mood_history(user_id);
CREATE INDEX idx_mood_history_recorded_at ON mood_history(recorded_at DESC);


-- =============================================
-- 6. PROACTIVE SETTINGS TABLE
-- =============================================
CREATE TABLE IF NOT EXISTS proactive_settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID UNIQUE NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    enabled BOOLEAN DEFAULT TRUE,
    morning_greeting BOOLEAN DEFAULT TRUE,
    night_message BOOLEAN DEFAULT TRUE,
    inactivity_threshold INTEGER DEFAULT 4,  -- hours
    mood_followup BOOLEAN DEFAULT TRUE,
    random_messages BOOLEAN DEFAULT TRUE,
    quiet_hours_start INTEGER DEFAULT 23,  -- 0-23
    quiet_hours_end INTEGER DEFAULT 7,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE proactive_settings ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can manage own proactive settings" ON proactive_settings
    FOR ALL USING (auth.uid() = user_id);


-- =============================================
-- 7. PROACTIVE MESSAGES LOG TABLE
-- =============================================
CREATE TABLE IF NOT EXISTS proactive_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    trigger_type TEXT NOT NULL,
    message TEXT NOT NULL,
    emotion TEXT,
    sent_at TIMESTAMPTZ DEFAULT NOW(),
    delivered BOOLEAN DEFAULT FALSE,
    opened BOOLEAN DEFAULT FALSE
);

-- Enable RLS
ALTER TABLE proactive_messages ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own proactive messages" ON proactive_messages
    FOR SELECT USING (auth.uid() = user_id);

-- Index
CREATE INDEX idx_proactive_messages_user_id ON proactive_messages(user_id);
CREATE INDEX idx_proactive_messages_sent_at ON proactive_messages(sent_at DESC);


-- =============================================
-- 8. FCM TOKENS TABLE
-- =============================================
CREATE TABLE IF NOT EXISTS fcm_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    token TEXT NOT NULL,
    device_info JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, token)
);

-- Enable RLS
ALTER TABLE fcm_tokens ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can manage own FCM tokens" ON fcm_tokens
    FOR ALL USING (auth.uid() = user_id);


-- =============================================
-- FUNCTIONS
-- =============================================

-- Function to search memories by vector similarity
CREATE OR REPLACE FUNCTION search_memories(
    p_user_id UUID,
    p_embedding vector(1536),
    p_limit INT DEFAULT 5,
    p_min_importance FLOAT DEFAULT 0.3
)
RETURNS TABLE (
    id UUID,
    memory_type TEXT,
    content TEXT,
    importance FLOAT,
    similarity FLOAT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        m.id,
        m.memory_type,
        m.content,
        m.importance,
        1 - (m.embedding <=> p_embedding) as similarity
    FROM memories m
    WHERE m.user_id = p_user_id
        AND m.importance >= p_min_importance
    ORDER BY m.embedding <=> p_embedding
    LIMIT p_limit;
END;
$$ LANGUAGE plpgsql;


-- Function to update conversation message count
CREATE OR REPLACE FUNCTION update_conversation_on_message()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE conversations
    SET 
        message_count = message_count + 1,
        last_message_at = NEW.created_at,
        updated_at = NOW()
    WHERE id = NEW.conversation_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for message count
CREATE TRIGGER trigger_update_conversation
    AFTER INSERT ON messages
    FOR EACH ROW
    EXECUTE FUNCTION update_conversation_on_message();


-- Function to auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply updated_at trigger to relevant tables
CREATE TRIGGER trigger_user_profiles_updated
    BEFORE UPDATE ON user_profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trigger_conversations_updated
    BEFORE UPDATE ON conversations
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trigger_proactive_settings_updated
    BEFORE UPDATE ON proactive_settings
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();


-- =============================================
-- INITIAL DATA / SEED
-- =============================================

-- No seed data needed - users will be created via auth


-- =============================================
-- VIEWS FOR ANALYTICS (Optional)
-- =============================================

-- User engagement summary view
CREATE OR REPLACE VIEW user_engagement_summary AS
SELECT 
    u.id as user_id,
    u.name,
    u.companion_name,
    u.relationship_started,
    EXTRACT(DAY FROM NOW() - u.relationship_started) as days_together,
    COUNT(DISTINCT c.id) as total_conversations,
    COALESCE(SUM(c.message_count), 0) as total_messages,
    u.last_active
FROM user_profiles u
LEFT JOIN conversations c ON u.id = c.user_id
GROUP BY u.id;
