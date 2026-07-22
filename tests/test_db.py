"""
Database & Models unit tests for code-Buddy.
"""
import os
import tempfile
import unittest
from database.db_manager import DatabaseManager
from database.models import Conversation, Message, Task, StudySession, Flashcard
from ai.study.study_manager import StudyManager

class TestDatabaseManager(unittest.TestCase):
    def setUp(self):
        self.temp_db_fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        self.db = DatabaseManager(self.temp_db_path)
        self.study_mgr = StudyManager(self.db)

    def tearDown(self):
        os.close(self.temp_db_fd)
        os.unlink(self.temp_db_path)

    def test_conversations_and_messages(self):
        conv = Conversation(id="conv-1", title="Test Conversation")
        self.db.create_conversation(conv)

        convs = self.db.get_conversations()
        self.assertEqual(len(convs), 1)
        self.assertEqual(convs[0].title, "Test Conversation")

        msg = Message(conversation_id="conv-1", sender="user", content="Hello code-Buddy!")
        self.db.add_message(msg)

        msgs = self.db.get_messages("conv-1")
        self.assertEqual(len(msgs), 1)
        self.assertEqual(msgs[0].content, "Hello code-Buddy!")

    def test_tasks_crud(self):
        task = Task(title="Test Linux Command", priority="high")
        self.db.add_task(task)

        tasks = self.db.get_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertFalse(tasks[0].completed)

        self.db.toggle_task(tasks[0].id, True)
        updated_tasks = self.db.get_tasks(completed=True)
        self.assertEqual(len(updated_tasks), 1)

    def test_xp_and_level_calculation(self):
        initial_xp = self.db.get_total_xp()
        self.assertEqual(initial_xp, 0)

        new_xp = self.db.add_xp(150)
        self.assertEqual(new_xp, 150)

        level, current_xp, next_threshold = self.study_mgr.calculate_level()
        self.assertEqual(level, 1)
        self.assertEqual(current_xp, 150)

    def test_flashcard_leitner_box(self):
        card = Flashcard(question="What command lists files?", answer="ls -la")
        card = self.db.add_flashcard(card)

        due_cards = self.db.get_due_flashcards()
        self.assertEqual(len(due_cards), 1)

        self.study_mgr.review_card(card.id, remembered=True)
        # Should increase Leitner box to 2
        with self.db._get_connection() as conn:
            row = conn.execute("SELECT box FROM flashcards WHERE id = ?", (card.id,)).fetchone()
            self.assertEqual(row["box"], 2)

if __name__ == "__main__":
    unittest.main()
