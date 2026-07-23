"""
Data structures and models for code-Buddy.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List

@dataclass
class Message:
    id: Optional[int] = None
    conversation_id: str = ""
    sender: str = "user"  # 'user', 'assistant', 'system'
    content: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    model: str = ""
    tokens: int = 0

@dataclass
class Conversation:
    id: str = ""
    title: str = "New Conversation"
    folder: str = "General"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class Task:
    id: Optional[int] = None
    title: str = ""
    description: str = ""
    completed: bool = False
    due_date: Optional[str] = None
    priority: str = "medium"  # low, medium, high
    category: str = "general"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class StudySession:
    id: Optional[int] = None
    duration_minutes: int = 25
    session_type: str = "pomodoro"  # pomodoro, short_break, long_break
    completed_at: str = field(default_factory=lambda: datetime.now().isoformat())
    xp_earned: int = 50
    notes: str = ""

@dataclass
class Flashcard:
    id: Optional[int] = None
    deck: str = "General"
    question: str = ""
    answer: str = ""
    box: int = 1  # Leitner box 1-5
    next_review: str = field(default_factory=lambda: datetime.now().isoformat())
    correct_count: int = 0
    incorrect_count: int = 0

@dataclass
class CommandLog:
    id: Optional[int] = None
    command: str = ""
    purpose: str = ""
    status: str = "executed"  # executed, rejected, failed
    executed_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class CalendarEvent:
    id: Optional[int] = None
    title: str = ""
    description: str = ""
    start_time: str = field(default_factory=lambda: datetime.now().isoformat())
    end_time: str = field(default_factory=lambda: datetime.now().isoformat())
    category: str = "general"
    recurring: str = "none"  # none, daily, weekly, monthly
    location: str = ""
    color: str = "#7C3AED"
    reminder_minutes: int = 15
    completed: bool = False

@dataclass
class EmailAccount:
    id: Optional[int] = None
    account_name: str = ""
    email: str = ""
    protocol: str = "IMAP"
    server: str = ""
    port: int = 993
    username: str = ""
    encrypted_password: str = ""
    is_active: bool = True

@dataclass
class EmailMessage:
    id: Optional[int] = None
    account_id: int = 0
    message_id: str = ""
    sender: str = ""
    subject: str = ""
    date: str = field(default_factory=lambda: datetime.now().isoformat())
    summary: str = ""
    priority: str = "normal"  # high, normal, low
    is_read: bool = False
    has_deadline: bool = False
    extracted_meeting: str = ""

@dataclass
class DocumentIndex:
    id: Optional[int] = None
    file_path: str = ""
    file_name: str = ""
    file_type: str = ""
    file_hash: str = ""
    content_text: str = ""
    keywords: str = ""
    summary: str = ""
    last_modified: str = field(default_factory=lambda: datetime.now().isoformat())
    indexed_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class CodeSymbol:
    id: Optional[int] = None
    project_path: str = ""
    file_path: str = ""
    symbol_name: str = ""
    symbol_type: str = "function"  # function, class, method, variable
    line_number: int = 1
    docstring: str = ""
    parent_symbol: str = ""
    dependencies: str = ""

@dataclass
class OCRRecord:
    id: Optional[int] = None
    source_type: str = "file"  # file, screenshot, clipboard
    file_path: str = ""
    extracted_text: str = ""
    language: str = "eng"
    confidence: float = 1.0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class WallpaperItem:
    id: Optional[int] = None
    title: str = ""
    prompt: str = ""
    category: str = "coding"
    image_path: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    is_favorite: bool = False

@dataclass
class Achievement:
    id: Optional[int] = None
    key: str = ""
    title: str = ""
    description: str = ""
    category: str = "general"
    xp_reward: int = 100
    icon: str = "🏆"
    unlocked: bool = False
    unlocked_at: Optional[str] = None
    progress: int = 0
    max_progress: int = 1
    is_hidden: bool = False

@dataclass
class CharacterProfile:
    id: Optional[int] = None
    character_id: str = "robot"
    name: str = "code-Buddy"
    voice: str = "default"
    color_palette: str = "purple"
    accessories_json: str = "{}"
    personality_traits: str = "friendly"
    walking_speed: float = 1.0
    animation_speed: float = 1.0

@dataclass
class MarketplaceItem:
    id: Optional[int] = None
    item_id: str = ""
    name: str = ""
    category: str = "theme"
    version: str = "1.0.0"
    author: str = "community"
    description: str = ""
    rating: float = 5.0
    screenshot_url: str = ""
    signature: str = ""
    is_installed: bool = False

