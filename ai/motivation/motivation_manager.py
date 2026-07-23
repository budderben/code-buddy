"""
Daily Motivational & Encouragement Manager for code-Buddy.
Generates personalized, non-repetitive quotes across Coding, Studying, Productivity,
Health, Creativity, Focus, and Mindfulness.
"""
import random
from typing import Dict, Any, List
from datetime import datetime

MOTIVATIONAL_QUOTES = {
    "coding": [
        "First, solve the problem. Then, write the code. — John Johnson",
        "Clean code always looks like it was written by someone who cares. — Robert C. Martin",
        "Experience is the name everyone gives to their mistakes. — Oscar Wilde",
        "Code is like humor. When you have to explain it, it’s bad. — Cory House",
        "Simplicity is prerequisite for reliability. — Edsger W. Dijkstra"
    ],
    "studying": [
        "The secret of getting ahead is getting started. — Mark Twain",
        "An investment in knowledge pays the best interest. — Benjamin Franklin",
        "Live as if you were to die tomorrow. Learn as if you were to live forever. — Mahatma Gandhi",
        "You don't have to be great to start, but you have to start to be great. — Zig Ziglar"
    ],
    "productivity": [
        "Focus on being productive instead of busy. — Tim Ferriss",
        "It’s not knowing what to do, it’s doing what you know. — Tony Robbins",
        "Small daily improvements over time lead to stunning results. — Robin Sharma",
        "Done is better than perfect. — Sheryl Sandberg"
    ],
    "health": [
        "Remember to stretch, hydrate, and rest your eyes during deep focus blocks!",
        "A 5-minute walk refreshes the mind and sharpens problem-solving skills.",
        "Take a deep breath. Good health powers great code!"
    ],
    "creativity": [
        "Creativity is intelligence having fun. — Albert Einstein",
        "You can’t use up creativity. The more you use, the more you have. — Maya Angelou"
    ],
    "focus": [
        "Starve your distractions, feed your focus.",
        "Where attention goes, energy flows and results show."
    ],
    "mindfulness": [
        "Mindfulness isn't difficult, we just need to remember to do it. — Sharon Salzberg",
        "Peace comes from within. Do not seek it without. — Buddha"
    ]
}

class MotivationManager:
    def __init__(self, db_manager=None):
        self.db = db_manager
        self.shown_history: List[str] = []

    def get_daily_message(self, category: str = "coding") -> Dict[str, Any]:
        """Get a personalized non-repetitive motivational message."""
        cat = category.lower()
        quotes = MOTIVATIONAL_QUOTES.get(cat, MOTIVATIONAL_QUOTES["coding"])
        
        # Filter unshown quotes
        available = [q for q in quotes if q not in self.shown_history]
        if not available:
            self.shown_history.clear()
            available = quotes

        chosen = random.choice(available)
        self.shown_history.append(chosen)

        # Contextual prefix based on time of day
        hour = datetime.now().hour
        time_greeting = "Good Morning!" if hour < 12 else ("Good Afternoon!" if hour < 18 else "Good Evening!")

        return {
            "category": cat.capitalize(),
            "quote": chosen,
            "greeting": time_greeting,
            "full_message": f"{time_greeting} {chosen}"
        }
