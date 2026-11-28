-- Additive Migration 002: Adaptive Decision & Outcome Logging
-- Rollback note: DROP TABLE IF EXISTS adaptive_decision_logs;

CREATE TABLE IF NOT EXISTS adaptive_decision_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    assessment_attempt_id INTEGER,
    score FLOAT NOT NULL,
    strategy VARCHAR(40) NOT NULL DEFAULT 'threshold',
    action VARCHAR(80) NOT NULL,
    outcome_score FLOAT,
    outcome_improved BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
