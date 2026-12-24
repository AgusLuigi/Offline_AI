-- SQLite Schema for Harnes² Session Management
-- Version: 1.0
-- Created: 04.12.2026

-- Haupt-Session-Tabelle
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    notebook_name TEXT NOT NULL,
    backup_file TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'active' -- active, completed, paused
);

-- Logs/Tasks Tabelle
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    phase TEXT NOT NULL, -- start, monitor, routing, feedback, diagnosis, cleanup, test
    task_type TEXT NOT NULL, -- block, module, agent
    task_name TEXT,
    status TEXT NOT NULL, -- success, warning, error, blocked
    details TEXT,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

-- Aggregiertes Ergebnis für jeden Lauf
CREATE TABLE IF NOT EXISTS run_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    version INTEGER DEFAULT 1,
    quality_score REAL,
    security_score REAL,
    execution_time_ms INTEGER,
    blocks_modified INTEGER,
    notes TEXT,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

-- Versionsverwaltung für Notebook-Verbesserungen
CREATE TABLE IF NOT EXISTS versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    version_number INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    comment TEXT,
    is_active BOOLEAN DEFAULT 0,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

-- Feedback-Tabelle für Multi-Turn-Evaluierung
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    turn_number INTEGER NOT NULL,
    user_rating REAL, -- 0-5 Befriedigung
    is_improvement BOOLEAN,
    improvement_type TEXT,
    notes TEXT,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

-- Index für schnelle Abfragen
CREATE INDEX IF NOT EXISTS idx_logs_session ON logs(session_id);
CREATE INDEX IF NOT EXISTS idx_logs_phase ON logs(phase);
CREATE INDEX IF NOT EXISTS idx_results_session ON run_results(session_id);
CREATE INDEX IF NOT EXISTS idx_versions_session ON versions(session_id);
CREATE INDEX IF NOT EXISTS idx_feedback_session ON feedback(session_id);

-- View für vollständige Session-Übersicht
CREATE VIEW IF NOT EXISTS session_dashboard AS
SELECT 
    s.id,
    s.notebook_name,
    s.created_at,
    s.status,
    COUNT(l.id) as total_logs,
    MAX(l.timestamp) as last_activity,
    AVG(r.quality_score) as avg_quality,
    AVG(r.security_score) as avg_security
FROM sessions s
LEFT JOIN logs l ON s.id = l.session_id
LEFT JOIN run_results r ON s.id = r.session_id
GROUP BY s.id;
