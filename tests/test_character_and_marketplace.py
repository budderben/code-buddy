"""
Unit tests for Character Manager, Customizer, Seasonal Engine, Achievement Manager, and Theme Marketplace.
"""
import unittest
from gui.desktop_pet.characters.character_manager import CharacterManager
from gui.desktop_pet.seasons import SeasonalEngine
from gui.desktop_pet.customization import CharacterCustomizer
from gamification.achievement_manager import AchievementManager
from plugins.marketplace.marketplace_manager import MarketplaceManager

class TestCharacterAndMarketplace(unittest.TestCase):
    def test_character_manager(self):
        mgr = CharacterManager()
        chars = mgr.get_character_list()
        self.assertEqual(len(chars), 9)
        self.assertTrue(mgr.set_active_character("cat"))
        self.assertEqual(mgr.get_active_character()["id"], "cat")

    def test_seasonal_engine(self):
        engine = SeasonalEngine()
        self.assertIn(engine.active_season, ["Spring", "Summer", "Autumn", "Winter"])
        engine.update_particles()

    def test_character_customizer(self):
        customizer = CharacterCustomizer()
        res = customizer.import_pack("nonexistent.zip")
        self.assertFalse(res.get("success", False))

    def test_achievement_manager(self):
        mgr = AchievementManager()
        lvl = mgr.calculate_level()
        self.assertIn("level", lvl)

    def test_marketplace_manager(self):
        mgr = MarketplaceManager()
        items = mgr.get_items()
        self.assertIsInstance(items, list)

if __name__ == "__main__":
    unittest.main()
