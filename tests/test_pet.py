"""
Desktop Pet & Renderer unit tests for code-Buddy.
"""
import unittest
from PySide6.QtCore import QPoint
from gui.desktop_pet.pet_renderer import PetRenderer

class TestPetRenderer(unittest.TestCase):
    def setUp(self):
        self.renderer = PetRenderer()

    def test_mood_transition(self):
        self.assertEqual(self.renderer.mood, "Happy")
        self.renderer.set_mood("Sleeping")
        self.assertEqual(self.renderer.mood, "Sleeping")

    def test_target_cursor_calculation(self):
        pet_pos = QPoint(100, 100)
        cursor_pos = QPoint(500, 500)
        self.renderer.set_target_cursor(pet_pos, cursor_pos)

        # Eye offset should be non-zero and pointing right and down
        self.assertGreater(self.renderer.eye_offset.x(), 0)
        self.assertGreater(self.renderer.eye_offset.y(), 0)

if __name__ == "__main__":
    unittest.main()
