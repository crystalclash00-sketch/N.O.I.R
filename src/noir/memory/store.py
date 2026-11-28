"""N.O.I.R. Persistent Unified Memory Fact Store."""

from __future__ import annotations

import uuid
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone

from backend.db.database import Database
from noir.memory.embeddings import compute_deterministic_embedding, cosine_similarity


class MemoryStore:
    """Persistent SQLite-backed Memory Fact Store with vector retrieval."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()

    def add_fact(
        self,
        user_id: str,
        content: str,
        category: str = "preference",
        source: str = "chat",
        confidence: float = 1.0,
    ) -> Dict[str, Any]:
        """Add a persistent memory fact and index its vector embedding."""
        fact_id = f"fact_{uuid.uuid4().hex[:12]}"
        clean_content = content.strip()

        with self.db.get_connection() as conn:
            # Ensure user exists to satisfy foreign key constraint
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id, username, role) VALUES (?, ?, 'user');",
                (user_id, user_id),
            )

            # Check for exact duplicate
            cursor = conn.execute(
                "SELECT fact_id FROM memory_facts WHERE user_id = ? AND content = ?;",
                (user_id, clean_content),
            )
            existing = cursor.fetchone()
            if existing:
                return self.get_fact(existing["fact_id"], user_id) or {}

            # Insert fact
            conn.execute(
                """
                INSERT INTO memory_facts (fact_id, user_id, category, content, source, confidence)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (fact_id, user_id, category, clean_content, source, confidence),
            )

            # Compute and store vector embedding
            embedding = compute_deterministic_embedding(clean_content)
            conn.execute(
                """
                INSERT INTO memory_embeddings (fact_id, user_id, embedding_json)
                VALUES (?, ?, ?);
                """,
                (fact_id, user_id, json.dumps(embedding)),
            )
            conn.commit()

        return {
            "fact_id": fact_id,
            "user_id": user_id,
            "category": category,
            "content": clean_content,
            "source": source,
            "confidence": confidence,
        }

    def get_fact(self, fact_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Fetch a specific memory fact."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM memory_facts WHERE fact_id = ? AND user_id = ?;",
                (fact_id, user_id),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_fact(self, fact_id: str, user_id: str, new_content: str) -> bool:
        """Update fact content and re-compute vector embedding."""
        clean_content = new_content.strip()
        embedding = compute_deterministic_embedding(clean_content)

        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE memory_facts
                SET content = ?, updated_at = CURRENT_TIMESTAMP
                WHERE fact_id = ? AND user_id = ?;
                """,
                (clean_content, fact_id, user_id),
            )
            if cursor.rowcount == 0:
                return False

            conn.execute(
                "UPDATE memory_embeddings SET embedding_json = ? WHERE fact_id = ?;",
                (json.dumps(embedding), fact_id),
            )
            conn.commit()
            return True

    def delete_fact(self, fact_id: str, user_id: str) -> bool:
        """Permanently delete a memory fact and its embedding."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM memory_facts WHERE fact_id = ? AND user_id = ?;",
                (fact_id, user_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def list_facts(
        self,
        user_id: str,
        category: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """List memory facts with optional category filter."""
        with self.db.get_connection() as conn:
            if category:
                cursor = conn.execute(
                    """
                    SELECT * FROM memory_facts
                    WHERE user_id = ? AND category = ?
                    ORDER BY updated_at DESC LIMIT ?;
                    """,
                    (user_id, category, limit),
                )
            else:
                cursor = conn.execute(
                    """
                    SELECT * FROM memory_facts
                    WHERE user_id = ?
                    ORDER BY updated_at DESC LIMIT ?;
                    """,
                    (user_id, limit),
                )
            return [dict(r) for r in cursor.fetchall()]

    def search_facts(
        self,
        query: str,
        user_id: str,
        top_k: int = 5,
        threshold: float = 0.05,
    ) -> List[Dict[str, Any]]:
        """Perform semantic similarity search over user memory facts."""
        query_vec = compute_deterministic_embedding(query)

        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT f.*, e.embedding_json
                FROM memory_facts f
                JOIN memory_embeddings e ON f.fact_id = e.fact_id
                WHERE f.user_id = ?;
                """,
                (user_id,),
            )
            candidates = cursor.fetchall()

        scored = []
        for row in candidates:
            emb = json.loads(row["embedding_json"])
            score = cosine_similarity(query_vec, emb)
            if score >= threshold:
                item = dict(row)
                item.pop("embedding_json", None)
                item["score"] = round(score, 4)
                scored.append(item)

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]

    def export_facts(self, user_id: str) -> str:
        """Export all user memory facts as JSON."""
        facts = self.list_facts(user_id, limit=10000)
        return json.dumps(facts, indent=2)

    def deduplicate(self, user_id: str) -> int:
        """Find and prune duplicate facts, keeping the most recently updated."""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                DELETE FROM memory_facts
                WHERE rowid NOT IN (
                    SELECT max(rowid)
                    FROM memory_facts
                    WHERE user_id = ?
                    GROUP BY content
                ) AND user_id = ?;
                """,
                (user_id, user_id),
            )
            deleted_count = cursor.rowcount
            conn.commit()
            return deleted_count
