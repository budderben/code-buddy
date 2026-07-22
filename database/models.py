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
