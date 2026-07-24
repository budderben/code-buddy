"""
Thread-safe SQLite Database Manager for code-Buddy.
"""
import os
import sqlite3
from typing import List, Optional, Dict, Any
from datetime import datetime
from .models import (
    Message, Conversation, Task, StudySession, Flashcard, CommandLog,
    CalendarEvent, EmailAccount, EmailMessage, DocumentIndex, CodeSymbol,
    OCRRecord, WallpaperItem, Achievement, CharacterProfile, MarketplaceItem
)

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
            self._purge_corrupted_flashcards(conn)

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

            # Calendar Events Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS calendar_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    start_time TEXT NOT NULL,
                    end_time TEXT NOT NULL,
                    category TEXT DEFAULT 'general',
                    recurring TEXT DEFAULT 'none',
                    location TEXT DEFAULT '',
                    color TEXT DEFAULT '#7C3AED',
                    reminder_minutes INTEGER DEFAULT 15,
                    completed INTEGER DEFAULT 0
                )
            """)

            # Email Accounts Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS email_accounts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    protocol TEXT DEFAULT 'IMAP',
                    server TEXT DEFAULT '',
                    port INTEGER DEFAULT 993,
                    username TEXT DEFAULT '',
                    encrypted_password TEXT DEFAULT '',
                    is_active INTEGER DEFAULT 1
                )
            """)

            # Email Messages Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS email_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_id INTEGER DEFAULT 0,
                    message_id TEXT DEFAULT '',
                    sender TEXT DEFAULT '',
                    subject TEXT DEFAULT '',
                    date TEXT NOT NULL,
                    summary TEXT DEFAULT '',
                    priority TEXT DEFAULT 'normal',
                    is_read INTEGER DEFAULT 0,
                    has_deadline INTEGER DEFAULT 0,
                    extracted_meeting TEXT DEFAULT ''
                )
            """)

            # Document Index Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS document_index (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT UNIQUE NOT NULL,
                    file_name TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    file_hash TEXT DEFAULT '',
                    content_text TEXT DEFAULT '',
                    keywords TEXT DEFAULT '',
                    summary TEXT DEFAULT '',
                    last_modified TEXT NOT NULL,
                    indexed_at TEXT NOT NULL
                )
            """)

            # Code Index Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS code_index (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_path TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    symbol_name TEXT NOT NULL,
                    symbol_type TEXT DEFAULT 'function',
                    line_number INTEGER DEFAULT 1,
                    docstring TEXT DEFAULT '',
                    parent_symbol TEXT DEFAULT '',
                    dependencies TEXT DEFAULT ''
                )
            """)

            # OCR Records Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ocr_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_type TEXT DEFAULT 'file',
                    file_path TEXT DEFAULT '',
                    extracted_text TEXT DEFAULT '',
                    language TEXT DEFAULT 'eng',
                    confidence REAL DEFAULT 1.0,
                    created_at TEXT NOT NULL
                )
            """)

            # Wallpapers Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS wallpapers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    prompt TEXT DEFAULT '',
                    category TEXT DEFAULT 'coding',
                    image_path TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    is_favorite INTEGER DEFAULT 0
                )
            """)

            # Achievements Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS achievements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    category TEXT DEFAULT 'general',
                    xp_reward INTEGER DEFAULT 100,
                    icon TEXT DEFAULT '🏆',
                    unlocked INTEGER DEFAULT 0,
                    unlocked_at TEXT,
                    progress INTEGER DEFAULT 0,
                    max_progress INTEGER DEFAULT 1,
                    is_hidden INTEGER DEFAULT 0
                )
            """)

            # Character Profiles Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS character_profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    character_id TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    voice TEXT DEFAULT 'default',
                    color_palette TEXT DEFAULT 'purple',
                    accessories_json TEXT DEFAULT '{}',
                    personality_traits TEXT DEFAULT 'friendly',
                    walking_speed REAL DEFAULT 1.0,
                    animation_speed REAL DEFAULT 1.0
                )
            """)

            # Marketplace Items Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS marketplace_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    category TEXT DEFAULT 'theme',
                    version TEXT DEFAULT '1.0.0',
                    author TEXT DEFAULT 'community',
                    description TEXT DEFAULT '',
                    rating REAL DEFAULT 5.0,
                    screenshot_url TEXT DEFAULT '',
                    signature TEXT DEFAULT '',
                    is_installed INTEGER DEFAULT 0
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

    def _purge_corrupted_flashcards(self, conn: sqlite3.Connection):
        """Purge flashcard rows containing unprintable binary gibberish from older PDF text extraction."""
        import re
        try:
            rows = conn.execute("SELECT id, question, answer FROM flashcards").fetchall()
            for r in rows:
                q, a = r["question"] or "", r["answer"] or ""
                unprintable_q = len(re.findall(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ue000-\uf8ff]", q))
                unprintable_a = len(re.findall(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ue000-\uf8ff]", a))
                if unprintable_q > 0 or unprintable_a > 0:
                    conn.execute("DELETE FROM flashcards WHERE id = ?", (r["id"],))
            conn.commit()
        except Exception:
            pass

    # --- Flashcards Operations ---
    def add_flashcard(self, card: Flashcard) -> Flashcard:
        import re
        # Sanitize text
        card.question = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ue000-\uf8ff]", "", card.question).strip()
        card.answer = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ue000-\uf8ff]", "", card.answer).strip()

        # Filter out dot leaders from Table of Contents (e.g. "Hello World ........ 12")
        card.answer = re.sub(r"\.{3,}\s*\d*", "", card.answer).strip()
        card.question = re.sub(r"\.{3,}\s*\d*", "", card.question).strip()

        if not card.question or not card.answer:
            return card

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
            if deck and deck != "All Decks":
                rows = conn.execute("SELECT * FROM flashcards WHERE deck = ? AND next_review <= ? ORDER BY id ASC", (deck, now_str)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM flashcards WHERE next_review <= ? ORDER BY id ASC", (now_str,)).fetchall()
            return [Flashcard(id=r["id"], deck=r["deck"], question=r["question"], answer=r["answer"],
                             box=r["box"], next_review=r["next_review"],
                             correct_count=r["correct_count"], incorrect_count=r["incorrect_count"]) for r in rows]

    def get_all_flashcards(self, deck: Optional[str] = None) -> List[Flashcard]:
        with self._get_connection() as conn:
            if deck and deck != "All Decks":
                rows = conn.execute("SELECT * FROM flashcards WHERE deck = ? ORDER BY id ASC", (deck,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM flashcards ORDER BY id ASC").fetchall()
            return [Flashcard(id=r["id"], deck=r["deck"], question=r["question"], answer=r["answer"],
                             box=r["box"], next_review=r["next_review"],
                             correct_count=r["correct_count"], incorrect_count=r["incorrect_count"]) for r in rows]

    def get_flashcard_decks(self) -> List[str]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT DISTINCT deck FROM flashcards ORDER BY deck ASC").fetchall()
            return [r["deck"] for r in rows if r["deck"]]

    def delete_flashcard(self, card_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM flashcards WHERE id = ?", (card_id,))
            conn.commit()
            return cursor.rowcount > 0

    def reset_deck_reviews(self, deck: Optional[str] = None):
        """Reset all cards or a specific deck's cards so they are immediately due for review."""
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            if deck and deck != "All Decks":
                conn.execute("UPDATE flashcards SET next_review = ? WHERE deck = ?", (now_str, deck))
            else:
                conn.execute("UPDATE flashcards SET next_review = ?", (now_str,))
            conn.commit()

    def get_flashcard_stats(self) -> Dict[str, Any]:
        with self._get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) as count FROM flashcards").fetchone()["count"]
            due = conn.execute("SELECT COUNT(*) as count FROM flashcards WHERE next_review <= ?", (datetime.now().isoformat(),)).fetchone()["count"]
            boxes = {}
            for b in range(1, 6):
                count = conn.execute("SELECT COUNT(*) as count FROM flashcards WHERE box = ?", (b,)).fetchone()["count"]
                boxes[f"box_{b}"] = count
            return {"total": total, "due": due, "boxes": boxes}

    def update_setting(self, key: str, value: str):
        with self._get_connection() as conn:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
            conn.commit()

    def get_setting(self, key: str, default: str = "") -> str:
        with self._get_connection() as conn:
            row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
            return row["value"] if row else default

    # --- Calendar Operations ---
    def add_calendar_event(self, event: CalendarEvent) -> CalendarEvent:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO calendar_events (title, description, start_time, end_time, category, recurring, location, color, reminder_minutes, completed) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (event.title, event.description, event.start_time, event.end_time, event.category, event.recurring, event.location, event.color, event.reminder_minutes, 1 if event.completed else 0)
            )
            event.id = cursor.lastrowid
            conn.commit()
        return event

    def get_calendar_events(self) -> List[CalendarEvent]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM calendar_events ORDER BY start_time ASC").fetchall()
            return [CalendarEvent(id=r["id"], title=r["title"], description=r["description"],
                                  start_time=r["start_time"], end_time=r["end_time"],
                                  category=r["category"], recurring=r["recurring"],
                                  location=r["location"], color=r["color"],
                                  reminder_minutes=r["reminder_minutes"], completed=bool(r["completed"])) for r in rows]

    def delete_calendar_event(self, event_id: int):
        with self._get_connection() as conn:
            conn.execute("DELETE FROM calendar_events WHERE id = ?", (event_id,))
            conn.commit()

    # --- Email Operations ---
    def add_email_message(self, email: EmailMessage) -> EmailMessage:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO email_messages (account_id, message_id, sender, subject, date, summary, priority, is_read, has_deadline, extracted_meeting) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (email.account_id, email.message_id, email.sender, email.subject, email.date, email.summary, email.priority, 1 if email.is_read else 0, 1 if email.has_deadline else 0, email.extracted_meeting)
            )
            email.id = cursor.lastrowid
            conn.commit()
        return email

    def get_email_messages(self, limit: int = 50) -> List[EmailMessage]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM email_messages ORDER BY date DESC LIMIT ?", (limit,)).fetchall()
            return [EmailMessage(id=r["id"], account_id=r["account_id"], message_id=r["message_id"],
                                 sender=r["sender"], subject=r["subject"], date=r["date"],
                                 summary=r["summary"], priority=r["priority"], is_read=bool(r["is_read"]),
                                 has_deadline=bool(r["has_deadline"]), extracted_meeting=r["extracted_meeting"]) for r in rows]

    # --- Document Index Operations ---
    def index_document(self, doc: DocumentIndex) -> DocumentIndex:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO document_index 
                (file_path, file_name, file_type, file_hash, content_text, keywords, summary, last_modified, indexed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (doc.file_path, doc.file_name, doc.file_type, doc.file_hash, doc.content_text, doc.keywords, doc.summary, doc.last_modified, doc.indexed_at))
            doc.id = cursor.lastrowid
            conn.commit()
        return doc

    def search_documents(self, query: str) -> List[DocumentIndex]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM document_index WHERE content_text LIKE ? OR keywords LIKE ? OR file_name LIKE ? ORDER BY id DESC LIMIT 50",
                (f"%{query}%", f"%{query}%", f"%{query}%")
            ).fetchall()
            return [DocumentIndex(id=r["id"], file_path=r["file_path"], file_name=r["file_name"],
                                 file_type=r["file_type"], file_hash=r["file_hash"],
                                 content_text=r["content_text"], keywords=r["keywords"],
                                 summary=r["summary"], last_modified=r["last_modified"],
                                 indexed_at=r["indexed_at"]) for r in rows]

    # --- Code Index Operations ---
    def add_code_symbol(self, sym: CodeSymbol) -> CodeSymbol:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO code_index (project_path, file_path, symbol_name, symbol_type, line_number, docstring, parent_symbol, dependencies)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (sym.project_path, sym.file_path, sym.symbol_name, sym.symbol_type, sym.line_number, sym.docstring, sym.parent_symbol, sym.dependencies))
            sym.id = cursor.lastrowid
            conn.commit()
        return sym

    def search_code_symbols(self, query: str) -> List[CodeSymbol]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM code_index WHERE symbol_name LIKE ? OR docstring LIKE ? ORDER BY id DESC LIMIT 50",
                (f"%{query}%", f"%{query}%")
            ).fetchall()
            return [CodeSymbol(id=r["id"], project_path=r["project_path"], file_path=r["file_path"],
                              symbol_name=r["symbol_name"], symbol_type=r["symbol_type"],
                              line_number=r["line_number"], docstring=r["docstring"],
                              parent_symbol=r["parent_symbol"], dependencies=r["dependencies"]) for r in rows]

    def clear_code_index(self, project_path: Optional[str] = None):
        with self._get_connection() as conn:
            if project_path:
                conn.execute("DELETE FROM code_index WHERE project_path = ?", (project_path,))
            else:
                conn.execute("DELETE FROM code_index")
            conn.commit()

    # --- OCR Records Operations ---
    def add_ocr_record(self, record: OCRRecord) -> OCRRecord:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO ocr_records (source_type, file_path, extracted_text, language, confidence, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (record.source_type, record.file_path, record.extracted_text, record.language, record.confidence, record.created_at)
            )
            record.id = cursor.lastrowid
            conn.commit()
        return record

    def get_ocr_records(self, limit: int = 50) -> List[OCRRecord]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM ocr_records ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
            return [OCRRecord(id=r["id"], source_type=r["source_type"], file_path=r["file_path"],
                              extracted_text=r["extracted_text"], language=r["language"],
                              confidence=r["confidence"], created_at=r["created_at"]) for r in rows]

    # --- Wallpapers Operations ---
    def add_wallpaper(self, wp: WallpaperItem) -> WallpaperItem:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO wallpapers (title, prompt, category, image_path, created_at, is_favorite) VALUES (?, ?, ?, ?, ?, ?)",
                (wp.title, wp.prompt, wp.category, wp.image_path, wp.created_at, 1 if wp.is_favorite else 0)
            )
            wp.id = cursor.lastrowid
            conn.commit()
        return wp

    def get_wallpapers(self) -> List[WallpaperItem]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM wallpapers ORDER BY id DESC").fetchall()
            return [WallpaperItem(id=r["id"], title=r["title"], prompt=r["prompt"],
                                  category=r["category"], image_path=r["image_path"],
                                  created_at=r["created_at"], is_favorite=bool(r["is_favorite"])) for r in rows]

    # --- Achievements Operations ---
    def init_achievements(self, default_achievements: List[Achievement]):
        with self._get_connection() as conn:
            for ach in default_achievements:
                conn.execute("""
                    INSERT OR IGNORE INTO achievements 
                    (key, title, description, category, xp_reward, icon, unlocked, unlocked_at, progress, max_progress, is_hidden)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (ach.key, ach.title, ach.description, ach.category, ach.xp_reward, ach.icon, 1 if ach.unlocked else 0, ach.unlocked_at, ach.progress, ach.max_progress, 1 if ach.is_hidden else 0))
            conn.commit()

    def get_achievements(self) -> List[Achievement]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM achievements ORDER BY id ASC").fetchall()
            return [Achievement(id=r["id"], key=r["key"], title=r["title"],
                                description=r["description"], category=r["category"],
                                xp_reward=r["xp_reward"], icon=r["icon"],
                                unlocked=bool(r["unlocked"]), unlocked_at=r["unlocked_at"],
                                progress=r["progress"], max_progress=r["max_progress"],
                                is_hidden=bool(r["is_hidden"])) for r in rows]

    def update_achievement_progress(self, key: str, increment: int = 1) -> Optional[Achievement]:
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM achievements WHERE key = ?", (key,)).fetchone()
            if not row:
                return None
            
            cur_prog = row["progress"] + increment
            max_prog = row["max_progress"]
            unlocked = row["unlocked"]
            unlocked_at = row["unlocked_at"]
            just_unlocked = False

            if cur_prog >= max_prog and not unlocked:
                unlocked = 1
                unlocked_at = now_str
                just_unlocked = True
                self.add_xp(row["xp_reward"])

            conn.execute("""
                UPDATE achievements SET progress = ?, unlocked = ?, unlocked_at = ? WHERE key = ?
            """, (cur_prog, unlocked, unlocked_at, key))
            conn.commit()

            return Achievement(
                id=row["id"], key=row["key"], title=row["title"], description=row["description"],
                category=row["category"], xp_reward=row["xp_reward"], icon=row["icon"],
                unlocked=bool(unlocked), unlocked_at=unlocked_at, progress=cur_prog,
                max_progress=max_prog, is_hidden=bool(row["is_hidden"])
            ) if just_unlocked else None

    # --- Character Profiles Operations ---
    def save_character_profile(self, profile: CharacterProfile):
        with self._get_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO character_profiles 
                (character_id, name, voice, color_palette, accessories_json, personality_traits, walking_speed, animation_speed)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (profile.character_id, profile.name, profile.voice, profile.color_palette, profile.accessories_json, profile.personality_traits, profile.walking_speed, profile.animation_speed))
            conn.commit()

    def get_character_profile(self, character_id: str) -> Optional[CharacterProfile]:
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM character_profiles WHERE character_id = ?", (character_id,)).fetchone()
            if row:
                return CharacterProfile(
                    id=row["id"], character_id=row["character_id"], name=row["name"],
                    voice=row["voice"], color_palette=row["color_palette"],
                    accessories_json=row["accessories_json"], personality_traits=row["personality_traits"],
                    walking_speed=row["walking_speed"], animation_speed=row["animation_speed"]
                )
            return None

    # --- Marketplace Items Operations ---
    def add_marketplace_item(self, item: MarketplaceItem):
        with self._get_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO marketplace_items 
                (item_id, name, category, version, author, description, rating, screenshot_url, signature, is_installed)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (item.item_id, item.name, item.category, item.version, item.author, item.description, item.rating, item.screenshot_url, item.signature, 1 if item.is_installed else 0))
            conn.commit()

    def get_marketplace_items(self) -> List[MarketplaceItem]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM marketplace_items ORDER BY id ASC").fetchall()
            return [MarketplaceItem(id=r["id"], item_id=r["item_id"], name=r["name"],
                                    category=r["category"], version=r["version"],
                                    author=r["author"], description=r["description"],
                                    rating=r["rating"], screenshot_url=r["screenshot_url"],
                                    signature=r["signature"], is_installed=bool(r["is_installed"])) for r in rows]

