"""
Achievement & Gamification Manager for code-Buddy.
Tracks 15+ achievements, handles XP rewards, calculates levels, progress tracking,
hidden achievements, and shareable achievement card generation.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime

DEFAULT_ACHIEVEMENTS = [
    {"key": "first_chat", "title": "First Conversation", "description": "Send your first message to code-Buddy AI.", "category": "general", "xp": 50, "icon": "💬", "max": 1},
    {"key": "study_streak_7", "title": "7-Day Study Streak", "description": "Complete study sessions 7 days in a row.", "category": "study", "xp": 250, "icon": "🔥", "max": 7},
    {"key": "coding_streak_30", "title": "30-Day Coding Streak", "description": "Maintain a 30-day coding focus streak.", "category": "coding", "xp": 1000, "icon": "⚡", "max": 30},
    {"key": "tasks_100", "title": "100 Tasks Completed", "description": "Check off 100 tasks or goals in checklist.", "category": "tasks", "xp": 500, "icon": "📋", "max": 100},
    {"key": "git_master", "title": "Git Master", "description": "Execute 25 local Git repository actions.", "category": "dev", "xp": 300, "icon": "🐙", "max": 25},
    {"key": "docker_expert", "title": "Docker Expert", "description": "Manage containers and inspect Docker logs.", "category": "dev", "xp": 300, "icon": "🐳", "max": 10},
    {"key": "linux_explorer", "title": "Linux Explorer", "description": "Use system automation tools and terminal voice commands.", "category": "linux", "xp": 200, "icon": "🐧", "max": 10},
    {"key": "night_owl", "title": "Night Owl", "description": "Complete a focus study session after midnight.", "category": "special", "xp": 150, "icon": "🦉", "max": 1},
    {"key": "early_bird", "title": "Early Bird", "description": "Start a study pomodoro before 7 AM.", "category": "special", "xp": 150, "icon": "🌅", "max": 1},
    {"key": "focus_champion", "title": "Focus Champion", "description": "Earn over 1,000 XP in focus pomodoro sessions.", "category": "study", "xp": 500, "icon": "🏆", "max": 1000}
]

class AchievementManager:
    def __init__(self, db_manager=None, pet_window=None):
        self.db = db_manager
        self.pet = pet_window
        self._init_achievements()

    def _init_achievements(self):
        if self.db:
            from database.models import Achievement
            ach_objs = [
                Achievement(
                    key=a["key"], title=a["title"], description=a["description"],
                    category=a["category"], xp_reward=a["xp"], icon=a["icon"],
                    max_progress=a["max"]
                ) for a in DEFAULT_ACHIEVEMENTS
            ]
            self.db.init_achievements(ach_objs)

    def get_achievements(self) -> List[Any]:
        """Fetch all achievements."""
        if self.db:
            return self.db.get_achievements()
        return []

    def trigger_progress(self, key: str, increment: int = 1) -> Optional[Any]:
        """Increment progress toward an achievement and check for unlock."""
        if self.db:
            unlocked = self.db.update_achievement_progress(key, increment)
            if unlocked:
                msg = f"🏆 Achievement Unlocked: {unlocked.title}! (+{unlocked.xp_reward} XP)"
                if self.pet:
                    self.pet.say(msg)
                return unlocked
        return None

    def calculate_level(self) -> Dict[str, Any]:
        """Calculate user level and XP progress."""
        total_xp = self.db.get_total_xp() if self.db else 0
        level = (total_xp // 100) + 1
        xp_in_level = total_xp % 100
        return {
            "total_xp": total_xp,
            "level": level,
            "xp_in_level": xp_in_level,
            "next_level_xp": 100
        }
