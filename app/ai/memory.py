from __future__ import annotations

from app.storage.database import Database


class MemoryBuilder:
    """Loads profile, mistakes, and sessions for prompt context."""

    def build_context(self, db: Database) -> dict:
        """Collect objects from SQLite for substitution into the tutor prompt."""
        profile = db.get_profile()
        weak_topics = db.get_top_mistakes(3)
        recent_sessions = db.get_recent_sessions(3)
        return {
            "profile": profile,
            "weak_topics": weak_topics,
            "recent_sessions": recent_sessions,
        }
