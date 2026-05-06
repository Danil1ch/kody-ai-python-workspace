from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from app.storage.models import Config, Mistake, Session, UserProfile


# Sessions with this summary are only used for streak; hidden from «recent sessions».
_STREAK_SUMMARY = "__streak_day__"


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Database:
    """SQLite access for Kody. Instantiate once and pass to UI layers."""

    def __init__(self, db_path: str | None = None) -> None:
        if db_path is None:
            from app.data_paths import kody_user_data_dir

            self.path = kody_user_data_dir() / "kody.db"
        else:
            self.path = Path(db_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: sqlite3.Connection | None = None
        self.connect()
        self.create_tables()

    def connect(self) -> None:
        if self._conn is None:
            self._conn = sqlite3.connect(str(self.path), check_same_thread=False)
            self._conn.row_factory = sqlite3.Row

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None

    def _c(self) -> sqlite3.Connection:
        if self._conn is None:
            self.connect()
        assert self._conn is not None
        return self._conn

    def create_tables(self) -> None:
        c = self._c()
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY,
                name TEXT DEFAULT '',
                goal TEXT DEFAULT '',
                level TEXT DEFAULT '',
                style TEXT DEFAULT '',
                language TEXT DEFAULT 'ru',
                interests TEXT DEFAULT '',
                created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS mistakes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT,
                error_type TEXT,
                frequency INTEGER DEFAULT 1,
                last_seen TEXT
            );
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id TEXT,
                summary TEXT,
                created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS config (
                id INTEGER PRIMARY KEY,
                api_key TEXT DEFAULT '',
                provider TEXT DEFAULT 'openrouter',
                model TEXT DEFAULT 'deepseek/deepseek-v4-flash',
                theme TEXT DEFAULT 'dark',
                language TEXT DEFAULT 'ru'
            );
            """
        )
        c.execute("INSERT OR IGNORE INTO user_profile (id) VALUES (1)")
        c.execute("INSERT OR IGNORE INTO config (id) VALUES (1)")
        c.commit()
        self._migrate_user_profile_current_lesson()
        self._migrate_config_use_web_main()
        self._migrate_config_os_language_seeded()

    def _migrate_user_profile_current_lesson(self) -> None:
        """Добавляет колонку последнего открытого урока (если ещё нет)."""
        try:
            self._c().execute(
                "ALTER TABLE user_profile ADD COLUMN current_lesson_id TEXT DEFAULT ''"
            )
            self._c().commit()
        except sqlite3.OperationalError:
            pass

    def _migrate_config_use_web_main(self) -> None:
        """Флаг главного окна: нативное или WebEngine."""
        try:
            self._c().execute(
                "ALTER TABLE config ADD COLUMN use_web_main INTEGER NOT NULL DEFAULT 1"
            )
            self._c().commit()
        except sqlite3.OperationalError:
            pass

    def _migrate_config_os_language_seeded(self) -> None:
        """Флаг: региональный язык UI уже применён (не перезаписывать при каждом входе)."""
        try:
            self._c().execute(
                "ALTER TABLE config ADD COLUMN os_language_seeded INTEGER NOT NULL DEFAULT 0"
            )
            self._c().commit()
        except sqlite3.OperationalError:
            pass

    def get_current_lesson_id(self) -> str:
        row = self._c().execute(
            "SELECT current_lesson_id FROM user_profile WHERE id = 1"
        ).fetchone()
        if not row:
            return ""
        return str(row["current_lesson_id"] or "").strip()

    def set_current_lesson_id(self, lesson_id: str) -> None:
        self._c().execute(
            "UPDATE user_profile SET current_lesson_id = ? WHERE id = 1",
            ((lesson_id or "").strip(),),
        )
        self._c().commit()

    def save_profile(self, profile: UserProfile) -> None:
        c = self._c()
        cur_lesson = self.get_current_lesson_id()
        c.execute(
            """INSERT OR REPLACE INTO user_profile
            (id,name,goal,level,style,language,interests,created_at,current_lesson_id)
            VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                profile.id,
                profile.name,
                profile.goal,
                profile.level,
                profile.style,
                profile.language,
                profile.interests,
                profile.created_at or _iso_now(),
                cur_lesson,
            ),
        )
        c.commit()

    def get_profile(self) -> UserProfile | None:
        c = self._c()
        row = c.execute("SELECT * FROM user_profile WHERE id = 1").fetchone()
        if not row:
            return None
        p = UserProfile(
            id=int(row["id"]),
            name=row["name"] or "",
            goal=row["goal"] or "",
            level=row["level"] or "",
            style=row["style"] or "",
            language=row["language"] or "ru",
            interests=row["interests"] or "",
            created_at=row["created_at"] or "",
        )
        if not p.goal.strip():
            return None
        return p

    def get_profile_always(self) -> UserProfile:
        """Строка профиля id=1 для Web/UI; допускает пустую цель."""
        c = self._c()
        row = c.execute("SELECT * FROM user_profile WHERE id = 1").fetchone()
        if not row:
            return UserProfile(id=1, created_at=_iso_now())
        return UserProfile(
            id=int(row["id"]),
            name=row["name"] or "",
            goal=row["goal"] or "",
            level=row["level"] or "",
            style=row["style"] or "",
            language=row["language"] or "ru",
            interests=row["interests"] or "",
            created_at=row["created_at"] or "",
        )

    def merge_profile_updates(
        self,
        *,
        name: object | None = None,
        goal: object | None = None,
        level: object | None = None,
        style: object | None = None,
    ) -> UserProfile:
        """Обновляет только поля с переданным значением (не None)."""
        p = self.get_profile_always()
        if name is not None:
            p.name = str(name).strip()
        if goal is not None:
            p.goal = str(goal).strip()
        if level is not None:
            p.level = str(level).strip()
        if style is not None:
            p.style = str(style).strip()
        if not (p.created_at or "").strip():
            p.created_at = _iso_now()
        self.save_profile(p)
        return p

    def save_config(self, config: Config) -> None:
        c = self._c()
        c.execute(
            """UPDATE config SET api_key=?, provider=?, model=?, theme=?,
            language=?, use_web_main=?, os_language_seeded=? WHERE id=1""",
            (
                config.api_key,
                config.provider,
                config.model,
                config.theme,
                config.language,
                1 if config.use_web_main else 0,
                1 if getattr(config, "os_language_seeded", False) else 0,
            ),
        )
        c.commit()

    def get_config(self) -> Config:
        c = self._c()
        row = c.execute("SELECT * FROM config WHERE id = 1").fetchone()
        if not row:
            return Config()
        use_web_main = True
        try:
            use_web_main = bool(row["use_web_main"])
        except (KeyError, IndexError):
            pass
        os_seeded = False
        try:
            os_seeded = bool(row["os_language_seeded"])
        except (KeyError, IndexError, TypeError):
            pass
        return Config(
            api_key=row["api_key"] or "",
            provider=row["provider"] or "openrouter",
            model=row["model"] or "deepseek/deepseek-v4-flash",
            theme=row["theme"] or "dark",
            language=row["language"] or "ru",
            use_web_main=use_web_main,
            os_language_seeded=os_seeded,
        )

    def record_streak_day(self) -> None:
        """Insert at most one row per local calendar day for streak calculation."""
        c = self._c()
        today = date.today().isoformat()
        exists = c.execute(
            """
            SELECT 1 FROM sessions
            WHERE summary = ? AND substr(created_at, 1, 10) = ?
            LIMIT 1
            """,
            (_STREAK_SUMMARY, today),
        ).fetchone()
        if exists:
            return
        c.execute(
            "INSERT INTO sessions (lesson_id, summary, created_at) VALUES (?,?,?)",
            ("", _STREAK_SUMMARY, _iso_now()),
        )
        c.commit()

    # Lesson progress tables were part of the old lesson-flow and are no longer used.

    def add_mistake(self, mistake: Mistake) -> None:
        c = self._c()
        now = _iso_now()
        r = c.execute(
            "SELECT id, frequency FROM mistakes WHERE topic = ? AND error_type = ?",
            (mistake.topic, mistake.error_type),
        ).fetchone()
        if r:
            c.execute(
                "UPDATE mistakes SET frequency = frequency + 1, last_seen = ? WHERE id = ?",
                (now, r["id"]),
            )
        else:
            c.execute(
                "INSERT INTO mistakes (topic, error_type, frequency, last_seen) VALUES (?,?,?,?)",
                (mistake.topic, mistake.error_type, mistake.frequency, now),
            )
        c.commit()

    def get_top_mistakes(self, limit: int = 3) -> list[Mistake]:
        c = self._c()
        rows = c.execute(
            "SELECT topic, error_type, frequency, last_seen FROM mistakes ORDER BY frequency DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [
            Mistake(
                topic=r["topic"] or "",
                error_type=r["error_type"] or "",
                frequency=int(r["frequency"] or 1),
                last_seen=r["last_seen"] or "",
            )
            for r in rows
        ]

    def add_session(self, session: Session) -> None:
        c = self._c()
        c.execute(
            "INSERT INTO sessions (lesson_id, summary, created_at) VALUES (?,?,?)",
            (session.lesson_id, session.summary, session.created_at or _iso_now()),
        )
        c.commit()

    def get_recent_sessions(self, limit: int = 3) -> list[Session]:
        c = self._c()
        rows = c.execute(
            """
            SELECT id, lesson_id, summary, created_at FROM sessions
            WHERE COALESCE(summary, '') != ?
            ORDER BY id DESC LIMIT ?
            """,
            (_STREAK_SUMMARY, limit),
        ).fetchall()
        return [
            Session(
                id=int(r["id"]),
                lesson_id=r["lesson_id"] or "",
                summary=r["summary"] or "",
                created_at=r["created_at"] or "",
            )
            for r in rows
        ]

    def get_streak(self) -> int:
        """Consecutive calendar days ending today or yesterday with any session activity."""

        c = self._c()
        rows = c.execute(
            """
            SELECT DISTINCT substr(created_at, 1, 10) AS d FROM sessions
            WHERE length(created_at) >= 10
            """
        ).fetchall()
        day_set = {str(r["d"]) for r in rows if r["d"]}
        if not day_set:
            return 0
        streak = 0
        d = date.today()
        if d.isoformat() not in day_set:
            d = d - timedelta(days=1)
        if d.isoformat() not in day_set:
            return 0
        while d.isoformat() in day_set:
            streak += 1
            d = d - timedelta(days=1)
        return streak
