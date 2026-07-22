"""
AI & Ollama Client unit tests for code-Buddy.
"""
import unittest
from ai.chat_engine.ollama_client import OllamaClient

class TestOllamaClient(unittest.TestCase):
    def setUp(self):
        self.client = OllamaClient("http://localhost:11434")

    def test_list_models_returns_list(self):
        models = self.client.list_models()
        self.assertIsInstance(models, list)
        self.assertGreater(len(models), 0)

if __name__ == "__main__":
    unittest.main()
