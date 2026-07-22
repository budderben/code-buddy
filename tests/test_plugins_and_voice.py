"""
Unit tests for Plugins, VoiceManager, and System Automation features.
"""
import sys
import os
import tempfile
import unittest
from PySide6.QtWidgets import QApplication
from database.db_manager import DatabaseManager
from voice.voice_manager import VoiceManager
from plugins.plugin_manager import PluginManager
from plugins.voice_plugin import VoiceAssistantPlugin
from plugins.automation_plugin import SystemAutomationPlugin
from plugins.security_audit_plugin import SecurityAuditPlugin
from automation.system_control import SystemControl

app = QApplication.instance() or QApplication(sys.argv)

class TestPluginsAndVoice(unittest.TestCase):
    def setUp(self):
        self.temp_db_fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        self.db = DatabaseManager(self.temp_db_path)
        self.voice = VoiceManager()


    def tearDown(self):
        os.close(self.temp_db_fd)
        os.unlink(self.temp_db_path)


    def test_voice_manager_initialization(self):
        self.assertTrue(self.voice.tts_enabled)
        self.assertFalse(self.voice.enabled)

    def test_plugin_discovery(self):
        plugin_mgr = PluginManager("plugins")
        plugin_mgr.discover_and_load({"db": self.db, "voice": self.voice})
        self.assertIn("Voice Assistant Plugin", plugin_mgr.plugins)
        self.assertIn("Linux System Automation Plugin", plugin_mgr.plugins)
        self.assertIn("Security Audit Log Plugin", plugin_mgr.plugins)

    def test_plugin_widgets_creation(self):
        v_plugin = VoiceAssistantPlugin()
        v_plugin.on_load({"voice": self.voice})
        w = v_plugin.get_widget()
        self.assertIsNotNone(w)

        a_plugin = SystemAutomationPlugin()
        a_plugin.on_load({})
        w_auto = a_plugin.get_widget()
        self.assertIsNotNone(w_auto)

        s_plugin = SecurityAuditPlugin()
        s_plugin.on_load({"db": self.db})
        w_sec = s_plugin.get_widget()
        self.assertIsNotNone(w_sec)

    def test_system_control_helpers(self):
        vol = SystemControl.get_volume()
        self.assertIsInstance(vol, int)
        bright = SystemControl.get_brightness()
        self.assertIsInstance(bright, int)
        env = SystemControl.get_desktop_env()
        self.assertIsInstance(env, str)

if __name__ == "__main__":
    unittest.main()
