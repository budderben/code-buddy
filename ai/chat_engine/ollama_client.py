"""
Ollama Local API Client & Streaming Thread Worker for code-Buddy.
"""
import json
import requests
from typing import List, Dict, Any, Callable
from PySide6.QtCore import QThread, Signal

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url.rstrip("/")

    def is_online(self) -> bool:
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return r.status_code == 200
        except Exception:
            return False

    def list_models(self) -> List[str]:
        """Fetch list of available models from Ollama."""
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=3)
            if r.status_code == 200:
                data = r.json()
                return [m["name"] for m in data.get("models", [])]
        except Exception:
            pass
        return ["qwen2.5:latest", "llama3:latest", "gemma2:latest", "mistral:latest"]

class OllamaWorkerThread(QThread):
    chunk_received = Signal(str)
    token_count_updated = Signal(int)
    finished_response = Signal(str, int)
    error_occurred = Signal(str)

    def __init__(self, base_url: str, model: str, messages: List[Dict[str, str]], temperature: float = 0.7, system_prompt: str = ""):
        super().__init__()
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.messages = messages
        self.temperature = temperature
        self.system_prompt = system_prompt
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True

    def run(self):
        full_payload_messages = []
        if self.system_prompt:
            full_payload_messages.append({"role": "system", "content": self.system_prompt})
        full_payload_messages.extend(self.messages)

        payload = {
            "model": self.model,
            "messages": full_payload_messages,
            "stream": True,
            "options": {
                "temperature": self.temperature
            }
        }

        full_content = ""
        eval_tokens = 0

        try:
            url = f"{self.base_url}/api/chat"
            with requests.post(url, json=payload, stream=True, timeout=120) as response:
                if response.status_code != 200:
                    self.error_occurred.emit(f"Ollama server returned error status: {response.status_code}")
                    return

                for line in response.iter_lines():
                    if self._is_cancelled:
                        break
                    if line:
                        chunk = json.loads(line.decode("utf-8"))
                        msg_chunk = chunk.get("message", {}).get("content", "")
                        if msg_chunk:
                            full_content += msg_chunk
                            self.chunk_received.emit(msg_chunk)

                        if "eval_count" in chunk:
                            eval_tokens = chunk["eval_count"]
                            self.token_count_updated.emit(eval_tokens)

                        if chunk.get("done", False):
                            break

            if not full_content and not self._is_cancelled:
                full_content = "[Offline Mode / Fallback] Ollama model did not yield a response. Ensure Ollama is running (`ollama serve`)."

            self.finished_response.emit(full_content, eval_tokens)

        except requests.exceptions.ConnectionError:
            err_msg = "Could not connect to Ollama at " + self.base_url + ".\nPlease start Ollama using `ollama serve` or `systemctl start ollama`."
            self.error_occurred.emit(err_msg)
        except Exception as e:
            self.error_occurred.emit(f"AI Streaming Error: {str(e)}")
