-- =========================================
-- NISTULA TECHNICAL ASSESSMENT
-- Unified Guest Messaging Platform Schema
-- =========================================


-- =========================================
-- GUESTS
-- =========================================

CREATE TABLE guests (

    id SERIAL PRIMARY KEY,

    guest_name VARCHAR(255) NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- =========================================
-- CONVERSATIONS
-- =========================================

CREATE TABLE conversations (

    id SERIAL PRIMARY KEY,

    guest_id INTEGER NOT NULL,

    booking_ref VARCHAR(255) NOT NULL,

    property_id VARCHAR(255) NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_guest
        FOREIGN KEY (guest_id)
        REFERENCES guests(id)
        ON DELETE CASCADE
);


-- =========================================
-- UNIQUE CONVERSATION CONSTRAINT
-- Prevents duplicate conversations
-- for same booking + guest
-- =========================================

CREATE UNIQUE INDEX unique_guest_booking
ON conversations (
    guest_id,
    booking_ref
);


-- =========================================
-- MESSAGES
-- =========================================

CREATE TABLE messages (

    id SERIAL PRIMARY KEY,

    conversation_id INTEGER NOT NULL,

    source VARCHAR(100) NOT NULL,

    guest_message TEXT NOT NULL,

    query_type VARCHAR(100) NOT NULL,

    drafted_reply TEXT NOT NULL,

    confidence_score FLOAT NOT NULL,

    action VARCHAR(100) NOT NULL,

    final_reply TEXT,

    is_agent_edited BOOLEAN DEFAULT FALSE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_conversation
        FOREIGN KEY (conversation_id)
        REFERENCES conversations(id)
        ON DELETE CASCADE
);


-- =========================================
-- INDEXES
-- Optimized for analytics/search
-- =========================================

CREATE INDEX idx_messages_query_type
ON messages(query_type);

CREATE INDEX idx_messages_action
ON messages(action);

CREATE INDEX idx_messages_created_at
ON messages(created_at);

CREATE INDEX idx_conversations_booking_ref
ON conversations(booking_ref);


-- =========================================
-- SAMPLE ANALYTICS QUERIES
-- =========================================

-- Complaint volume
-- SELECT COUNT(*) FROM messages
-- WHERE query_type = 'complaint';


-- Escalated conversations
-- SELECT * FROM messages
-- WHERE action = 'escalate';


-- Auto-send success rate
-- SELECT action, COUNT(*)
-- FROM messages
-- GROUP BY action;


-- =========================================
-- HARDEST DESIGN DECISION
-- =========================================
/*
The hardest design decision was determining where AI should be trusted versus where deterministic operational logic should take control.

Initially, I considered using LLM-based intent classification for all routing decisions. However, during testing I realized that operationally critical workflows such as emergencies, complaints, refunds, and safety-related situations require deterministic and explainable handling.

This led me to adopt a hybrid architecture:
- deterministic safety and escalation logic
- weighted operational classification
- AI-assisted contextual drafting

This design balances operational reliability, explainability, graceful degradation, AI flexibility, and safety-oriented workflow control. I believe this architecture is more production-realistic than relying entirely on generative AI for orchestration decisions.
*/