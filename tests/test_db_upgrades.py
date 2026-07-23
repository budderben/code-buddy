"""
Unit tests for Database schema upgrades and new CRUD operations.
"""
import unittest
import os
from database.db_manager import DatabaseManager
from database.models import (
    CalendarEvent, EmailMessage, DocumentIndex, CodeSymbol,
    OCRRecord, WallpaperItem, Achievement, CharacterProfile, MarketplaceItem
)

class TestDatabaseUpgrades(unittest.TestCase):
    def setUp(self):
        self.db_path = "tests/test_upgrades.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.db = DatabaseManager(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_calendar_events(self):
        ev = CalendarEvent(title="Test Event", start_time="2026-07-23T12:00:00", end_time="2026-07-23T13:00:00")
        created = self.db.add_calendar_event(ev)
        self.assertIsNotNone(created.id)
        events = self.db.get_calendar_events()
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].title, "Test Event")

    def test_email_messages(self):
        msg = EmailMessage(account_id=1, sender="test@example.com", subject="Hello", summary="Test summary")
        created = self.db.add_email_message(msg)
        self.assertIsNotNone(created.id)
        messages = self.db.get_email_messages()
        self.assertEqual(len(messages), 1)

    def test_document_index(self):
        doc = DocumentIndex(file_path="/path/test.txt", file_name="test.txt", file_type="TXT", content_text="Sample text")
        created = self.db.index_document(doc)
        self.assertIsNotNone(created.id)
        res = self.db.search_documents("Sample")
        self.assertEqual(len(res), 1)

    def test_code_index(self):
        sym = CodeSymbol(project_path="/proj", file_path="/proj/main.py", symbol_name="my_func", symbol_type="function")
        created = self.db.add_code_symbol(sym)
        self.assertIsNotNone(created.id)
        res = self.db.search_code_symbols("my_func")
        self.assertEqual(len(res), 1)

    def test_achievements_and_xp(self):
        ach = Achievement(key="test_ach", title="Test Badge", max_progress=1, xp_reward=100)
        self.db.init_achievements([ach])
        unlocked = self.db.update_achievement_progress("test_ach", 1)
        self.assertIsNotNone(unlocked)
        self.assertTrue(unlocked.unlocked)
        self.assertEqual(self.db.get_total_xp(), 100)

if __name__ == "__main__":
    unittest.main()
