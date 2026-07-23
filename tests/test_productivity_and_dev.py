"""
Unit tests for Productivity and Dev Tools modules: Calendar, Email, Docker, GitHub, Code Indexer, Voice Terminal.
"""
import unittest
from productivity.calendar.calendar_manager import CalendarManager
from productivity.email.email_assistant import EmailAssistant
from dev_tools.docker_manager.docker_controller import DockerController
from dev_tools.github_integration.github_manager import GitHubManager
from dev_tools.code_indexing.code_indexer import CodeIndexer
from voice.voice_terminal import VoiceTerminalEngine

class TestProductivityAndDev(unittest.TestCase):
    def test_calendar_manager(self):
        mgr = CalendarManager()
        rem = mgr.check_proactive_reminders()
        self.assertIsNone(rem)

    def test_email_assistant(self):
        assistant = EmailAssistant()
        emails = assistant.fetch_unread_emails()
        self.assertGreaterEqual(len(emails), 1)

    def test_docker_controller(self):
        controller = DockerController()
        containers = controller.list_containers()
        self.assertGreaterEqual(len(containers), 1)

    def test_github_manager(self):
        mgr = GitHubManager()
        repos = mgr.list_repositories()
        self.assertGreaterEqual(len(repos), 1)

    def test_code_indexer(self):
        indexer = CodeIndexer()
        res = indexer.index_project("ai")
        self.assertTrue(res["success"])

    def test_voice_terminal(self):
        engine = VoiceTerminalEngine()
        parsed = engine.parse_spoken_command("open terminal")
        self.assertIn("target_command", parsed)

if __name__ == "__main__":
    unittest.main()
