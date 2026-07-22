"""
Thread-safe SQLite Database Manager for code-Buddy.
"""
import os
import sqlite3
from typing import List, Optional, Dict, Any
from datetime import datetime
from .models import Message, Conversation, Task, StudySession, Flashcard, CommandLog

class DatabaseManager:
    def __init__(self, db_path: str = "database/code_buddy.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Initialize database tables if they do not exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Conversations Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    folder TEXT DEFAULT 'General',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            # Messages Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    sender TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    model TEXT DEFAULT '',
                    tokens INTEGER DEFAULT 0,
                    FOREIGN KEY (conversation_id) REFERENCES conversations (id) ON DELETE CASCADE
                )
            """)

            # Tasks Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    completed INTEGER DEFAULT 0,
                    due_date TEXT,
                    priority TEXT DEFAULT 'medium',
                    category TEXT DEFAULT 'general',
                    created_at TEXT NOT NULL
                )
            """)

            # Study Sessions Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS study_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    duration_minutes INTEGER NOT NULL,
                    session_type TEXT NOT NULL,
                    completed_at TEXT NOT NULL,
                    xp_earned INTEGER DEFAULT 0,
                    notes TEXT DEFAULT ''
                )
            """)

            # Flashcards Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS flashcards (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    deck TEXT DEFAULT 'General',
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    box INTEGER DEFAULT 1,
                    next_review TEXT NOT NULL,
                    correct_count INTEGER DEFAULT 0,
                    incorrect_count INTEGER DEFAULT 0
                )
            """)

            # Command Logs Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS command_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    command TEXT NOT NULL,
                    purpose TEXT DEFAULT '',
                    status TEXT NOT NULL,
                    executed_at TEXT NOT NULL
                )
            """)

            # User Settings Key-Value Store
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)

            # User Gamification / Stats Store
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_stats (
                    key TEXT PRIMARY KEY,
                    value INTEGER DEFAULT 0
                )
            """)

            conn.commit()

    # --- Conversation & Message Operations ---
    def create_conversation(self, conv: Conversation) -> Conversation:
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO conversations (id, title, folder, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (conv.id, conv.title, conv.folder, conv.created_at, conv.updated_at)
            )
            conn.commit()
        return conv

    def get_conversations(self) -> List[Conversation]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM conversations ORDER BY updated_at DESC").fetchall()
            return [Conversation(id=r["id"], title=r["title"], folder=r["folder"],
                                 created_at=r["created_at"], updated_at=r["updated_at"]) for r in rows]

    def delete_conversation(self, conv_id: str):
        with self._get_connection() as conn:
            conn.execute("DELETE FROM messages WHERE conversation_id = ?", (conv_id,))
            conn.execute("DELETE FROM conversations WHERE id = ?", (conv_id,))
            conn.commit()

    def add_message(self, msg: Message) -> Message:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (conversation_id, sender, content, timestamp, model, tokens) VALUES (?, ?, ?, ?, ?, ?)",
                (msg.conversation_id, msg.sender, msg.content, msg.timestamp, msg.model, msg.tokens)
            )
            msg.id = cursor.lastrowid
            cursor.execute("UPDATE conversations SET updated_at = ? WHERE id = ?", (datetime.now().isoformat(), msg.conversation_id))
            conn.commit()
        return msg

    def get_messages(self, conversation_id: str) -> List[Message]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM messages WHERE conversation_id = ? ORDER BY id ASC", (conversation_id,)).fetchall()
            return [Message(id=r["id"], conversation_id=r["conversation_id"], sender=r["sender"],
                            content=r["content"], timestamp=r["timestamp"], model=r["model"], tokens=r["tokens"]) for r in rows]

    def search_messages(self, query: str) -> List[Message]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM messages WHERE content LIKE ? ORDER BY id DESC LIMIT 50", (f"%{query}%",)).fetchall()
            return [Message(id=r["id"], conversation_id=r["conversation_id"], sender=r["sender"],
                            content=r["content"], timestamp=r["timestamp"], model=r["model"], tokens=r["tokens"]) for r in rows]

    # --- Tasks Operations ---
    def add_task(self, task: Task) -> Task:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tasks (title, description, completed, due_date, priority, category, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (task.title, task.description, 1 if task.completed else 0, task.due_date, task.priority, task.category, task.created_at)
            )
            task.id = cursor.lastrowid
            conn.commit()
        return task

    def get_tasks(self, completed: Optional[bool] = None) -> List[Task]:
        with self._get_connection() as conn:
            if completed is None:
                rows = conn.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
            else:
                rows = conn.execute("SELECT * FROM tasks WHERE completed = ? ORDER BY id DESC", (1 if completed else 0,)).fetchall()
            return [Task(id=r["id"], title=r["title"], description=r["description"],
                         completed=bool(r["completed"]), due_date=r["due_date"],
                         priority=r["priority"], category=r["category"], created_at=r["created_at"]) for r in rows]

    def toggle_task(self, task_id: int, completed: bool):
        with self._get_connection() as conn:
            conn.execute("UPDATE tasks SET completed = ? WHERE id = ?", (1 if completed else 0, task_id))
            conn.commit()

    def delete_task(self, task_id: int):
        with self._get_connection() as conn:
            conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()

    # --- Gamification / Stats ---
    def add_xp(self, xp: int) -> int:
        with self._get_connection() as conn:
            row = conn.execute("SELECT value FROM user_stats WHERE key = 'total_xp'").fetchone()
            current_xp = row["value"] if row else 0
            new_xp = current_xp + xp
            conn.execute("INSERT OR REPLACE INTO user_stats (key, value) VALUES ('total_xp', ?)", (new_xp,))
            conn.commit()
            return new_xp

    def get_total_xp(self) -> int:
        with self._get_connection() as conn:
            row = conn.execute("SELECT value FROM user_stats WHERE key = 'total_xp'").fetchone()
            return row["value"] if row else 0

    def add_study_session(self, session: StudySession):
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO study_sessions (duration_minutes, session_type, completed_at, xp_earned, notes) VALUES (?, ?, ?, ?, ?)",
                (session.duration_minutes, session.session_type, session.completed_at, session.xp_earned, session.notes)
            )
            conn.commit()
        self.add_xp(session.xp_earned)

    # --- Command Logs ---
    def log_command(self, cmd_log: CommandLog):
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO command_logs (command, purpose, status, executed_at) VALUES (?, ?, ?, ?)",
                (cmd_log.command, cmd_log.purpose, cmd_log.status, cmd_log.executed_at)
            )
            conn.commit()

    def get_command_logs(self, limit: int = 50) -> List[CommandLog]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM command_logs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
            return [CommandLog(id=r["id"], command=r["command"], purpose=r["purpose"],
                               status=r["status"], executed_at=r["executed_at"]) for r in rows]


    # --- Flashcards Operations ---
    def add_flashcard(self, card: Flashcard) -> Flashcard:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO flashcards (deck, question, answer, box, next_review, correct_count, incorrect_count) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (card.deck, card.question, card.answer, card.box, card.next_review, card.correct_count, card.incorrect_count)
            )
            card.id = cursor.lastrowid
            conn.commit()
        return card

    def get_due_flashcards(self, deck: Optional[str] = None) -> List[Flashcard]:
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            if deck:
                rows = conn.execute("SELECT * FROM flashcards WHERE deck = ? AND next_review <= ? ORDER BY id ASC", (deck, now_str)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM flashcards WHERE next_review <= ? ORDER BY id ASC", (now_str,)).fetchall()
            return [Flashcard(id=r["id"], deck=r["deck"], question=r["question"], answer=r["answer"],
                             box=r["box"], next_review=r["next_review"],
                             correct_count=r["correct_count"], incorrect_count=r["incorrect_count"]) for r in rows]

    def update_setting(self, key: str, value: str):
        with self._get_connection() as conn:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
            conn.commit()

    def get_setting(self, key: str, default: str = "") -> str:
        with self._get_connection() as conn:
            row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
            return row["value"] if row else default
