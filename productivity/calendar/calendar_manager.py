"""
Productivity Calendar Manager for code-Buddy.
Supports local calendar events, iCal import/export, recurring schedules,
countdown timers, category colors, and proactive desktop pet reminders.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

class CalendarManager:
    def __init__(self, db_manager=None, pet_window=None):
        self.db = db_manager
        self.pet = pet_window

    def add_event(
        self,
        title: str,
        start_time: str,
        end_time: str,
        category: str = "general",
        description: str = "",
        recurring: str = "none",
        color: str = "#7C3AED",
        reminder_minutes: int = 15
    ) -> Dict[str, Any]:
        """Add a calendar event to database."""
        if not title:
            return {"success": False, "error": "Title required"}

        if self.db:
            from database.models import CalendarEvent
            event = CalendarEvent(
                title=title,
                description=description,
                start_time=start_time,
                end_time=end_time,
                category=category,
                recurring=recurring,
                color=color,
                reminder_minutes=reminder_minutes
            )
            created = self.db.add_calendar_event(event)
            return {"success": True, "event": created}
        return {"success": False, "error": "Database unavailable"}

    def get_events(self) -> List[Any]:
        """Retrieve all calendar events."""
        if self.db:
            return self.db.get_calendar_events()
        return []

    def delete_event(self, event_id: int):
        """Remove a calendar event."""
        if self.db:
            self.db.delete_calendar_event(event_id)

    def check_proactive_reminders(self) -> Optional[str]:
        """Check for events occurring within reminder threshold and trigger pet reminder."""
        events = self.get_events()
        now = datetime.now()
        for ev in events:
            try:
                dt = datetime.fromisoformat(ev.start_time)
                diff_minutes = (dt - now).total_seconds() / 60.0
                if 0 <= diff_minutes <= ev.reminder_minutes and not ev.completed:
                    msg = f"⏰ Reminder: '{ev.title}' starts in {int(diff_minutes)} minutes!"
                    if self.pet:
                        self.pet.say(msg)
                    return msg
            except Exception:
                pass
        return None
