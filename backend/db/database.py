"""N.O.I.R. SQLite Database Engine & Migration Manager with Swarm & Memory Tables."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional
from noir.core.config import get_noir_home


def get_default_db_path() -> Path:
    """Return default SQLite database path (~/.noir/data/noir.sqlite3)."""
    db_dir = get_noir_home() / "data"
    db_dir.mkdir(parents=True, exist_ok=True)
    return db_dir / "noir.sqlite3"


class Database:
    """Persistent SQLite database manager with WAL mode for N.O.I.R."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or get_default_db_path()
        self._init_db()

    def get_connection(self) -> sqlite3.Connection:
        """Create and configure a SQLite connection."""
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        # Enable Write-Ahead Logging (WAL) for high-performance concurrent reads
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def connection(self) -> sqlite3.Connection:
        """Alias for get_connection supporting context manager protocol."""
        return self.get_connection()

    def initialize(self) -> None:
        """Public alias to initialize or migrate database schema."""
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the core database schema."""
        with self.get_connection() as conn:
            # 1. Users Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    role TEXT NOT NULL DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

            # 2. Scoped API Keys Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS api_keys (
                    key_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    key_hash TEXT NOT NULL,
                    scopes TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    revoked INTEGER NOT NULL DEFAULT 0,
                    last_used_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
                """
            )

            # 3. Devices Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS devices (
                    device_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    device_name TEXT NOT NULL,
                    public_key TEXT,
                    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
                """
            )

            # 4. Tasks Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    priority INTEGER NOT NULL DEFAULT 3,
                    status TEXT NOT NULL DEFAULT 'pending',
                    due_date TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
                """
            )

            # 5. Persistent Memory Facts Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS memory_facts (
                    fact_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    category TEXT NOT NULL DEFAULT 'preference',
                    content TEXT NOT NULL,
                    source TEXT NOT NULL DEFAULT 'chat',
                    confidence REAL NOT NULL DEFAULT 1.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
                """
            )

            # 6. Memory Vector Embeddings Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS memory_embeddings (
                    fact_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    embedding_json TEXT NOT NULL,
                    FOREIGN KEY (fact_id) REFERENCES memory_facts(fact_id) ON DELETE CASCADE
                );
                """
            )

            # 7. Asynchronous Swarm Jobs Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS swarm_jobs (
                    job_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    dag_json TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    progress REAL NOT NULL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
                """
            )

            # 8. Swarm Task Nodes Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS swarm_task_nodes (
                    node_id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL,
                    agent_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    dependencies_json TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    result_json TEXT,
                    error_text TEXT,
                    started_at TIMESTAMP,
                    finished_at TIMESTAMP,
                    FOREIGN KEY (job_id) REFERENCES swarm_jobs(job_id) ON DELETE CASCADE
                );
                """
            )

            # 9. Cross-Device Synchronization Queue Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sync_queue (
                    sync_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    device_id TEXT NOT NULL,
                    entity_type TEXT NOT NULL,
                    encrypted_delta TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
                """
            )

            # 10. Security Audit Log Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_logs (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    key_id TEXT,
                    action TEXT NOT NULL,
                    endpoint TEXT NOT NULL,
                    ip_address TEXT,
                    status_code INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

            # 11. Secretary Routines Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS secretary_routines (
                    routine_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    recurrence TEXT NOT NULL DEFAULT 'daily',
                    time_of_day TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
                """
            )

            # 12. Secretary Reminders Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS secretary_reminders (
                    reminder_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    message TEXT NOT NULL,
                    due_at TIMESTAMP NOT NULL,
                    is_completed INTEGER NOT NULL DEFAULT 0,
                    priority TEXT NOT NULL DEFAULT 'normal',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
                """
            )

            # 13. HSC Syllabus Topics Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS hsc_syllabus_topics (
                    topic_id TEXT PRIMARY KEY,
                    subject TEXT NOT NULL,
                    paper INTEGER NOT NULL DEFAULT 1,
                    chapter TEXT NOT NULL,
                    title TEXT NOT NULL,
                    difficulty TEXT NOT NULL DEFAULT 'medium',
                    mastery_score REAL NOT NULL DEFAULT 0.0,
                    last_revised_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

            # 14. HSC Formula Vault Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS hsc_formula_vault (
                    formula_id TEXT PRIMARY KEY,
                    subject TEXT NOT NULL,
                    chapter TEXT NOT NULL,
                    title TEXT NOT NULL,
                    latex_expression TEXT NOT NULL,
                    variables_json TEXT NOT NULL DEFAULT '{}',
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

            # 15. HSC Study Sessions Log Table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS hsc_study_sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    topic_id TEXT,
                    duration_minutes INTEGER NOT NULL,
                    notes TEXT,
                    score REAL,
                    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                );
                """
            )

            # Seed default owner user if table is empty
            cursor = conn.execute("SELECT COUNT(*) as count FROM users;")
            if cursor.fetchone()["count"] == 0:
                conn.execute(
                    """
                    INSERT INTO users (user_id, username, role)
                    VALUES ('usr_owner_001', 'owner', 'admin');
                    """
                )
            conn.commit()


_global_db: Optional[Database] = None


def get_database(db_path: Optional[Path] = None) -> Database:
    """Return singleton or initialized Database instance."""
    global _global_db
    if _global_db is None or db_path is not None:
        _global_db = Database(db_path=db_path)
    return _global_db

