"""
Study Manager for code-Buddy ADHD Study Companion.
Includes gamification XP, level milestones, Leitner flashcard review, and non-judgmental user encouragement.
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from database.db_manager import DatabaseManager
from database.models import Flashcard

ENCOURAGING_MESSAGES = [
    "Every small step counts! You're making progress.",
    "Focusing can be tough, but you're doing awesome!",
    "Remember to take deep breaths and stay hydrated.",
    "Don't worry about perfection; momentum is what matters!",
    "Great effort! Be proud of showing up today.",
    "Take it one task at a time. You've got this!"
]

class StudyManager:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def get_encouragement(self) -> str:
        return random.choice(ENCOURAGING_MESSAGES)

    def calculate_level(self) -> Tuple[int, int, int]:
        """Returns (current_level, current_xp_in_level, xp_needed_for_next_level)."""
        total_xp = self.db.get_total_xp()
        level = 1
        xp_threshold = 200

        while total_xp >= xp_threshold:
            total_xp -= xp_threshold
            level += 1
            xp_threshold = int(xp_threshold * 1.25)

        return level, total_xp, xp_threshold

    def review_card(self, card_id: int, remembered: bool):
        """Update flashcard Leitner box and schedule next review date."""
        with self.db._get_connection() as conn:
            row = conn.execute("SELECT * FROM flashcards WHERE id = ?", (card_id,)).fetchone()
            if not row:
                return

            current_box = row["box"]
            correct = row["correct_count"]
            incorrect = row["incorrect_count"]

            if remembered:
                new_box = min(5, current_box + 1)
                correct += 1
                days = 2 ** (new_box - 1)  # 1, 2, 4, 8, 16 days interval
            else:
                new_box = 1
                incorrect += 1
                days = 1

            next_review = (datetime.now() + timedelta(days=days)).isoformat()

            conn.execute("""
                UPDATE flashcards
                SET box = ?, next_review = ?, correct_count = ?, incorrect_count = ?
                WHERE id = ?
            """, (new_box, next_review, correct, incorrect, card_id))
            conn.commit()

        if remembered:
            self.db.add_xp(15)

    def generate_quiz_cards_from_text(self, text: str, deck: str = "General") -> int:
        """Create basic flashcards by parsing bullet points or lines."""
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        added = 0
        for line in lines:
            if ":" in line:
                q, a = line.split(":", 1)
                if q.strip() and a.strip():
                    card = Flashcard(deck=deck, question=q.strip(), answer=a.strip())
                    self.db.add_flashcard(card)
                    added += 1
            elif "-" in line and len(line) > 10:
                parts = line.split("-", 1)
                card = Flashcard(deck=deck, question=parts[0].strip(), answer=parts[1].strip())
                self.db.add_flashcard(card)
                added += 1
        return added
