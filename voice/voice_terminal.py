"""
Voice-Controlled Terminal Engine for code-Buddy.
Processes spoken or typed terminal commands, checks for destructive safety triggers,
executes authorized commands safely, and logs execution history.
"""
import subprocess
from typing import Dict, Any, List
from datetime import datetime

DESTRUCTIVE_KEYWORDS = ["rm", "remove", "drop", "delete", "format", "shutdown", "reboot", "pkill"]

VOICE_COMMAND_ALIASES = {
    "open terminal": "konsole || gnome-terminal || xterm",
    "create folder": "mkdir -p new_folder",
    "search files": "find . -type f | head -n 20",
    "run git status": "git status",
    "open vs code": "code .",
    "build project": "python3 -m unittest discover -s tests/",
    "launch docker": "docker ps",
    "run python script": "python3 main.py"
}

class VoiceTerminalEngine:
    def __init__(self, db_manager=None):
        self.db = db_manager
        self.command_history: List[Dict[str, Any]] = []

    def parse_spoken_command(self, speech_text: str) -> Dict[str, Any]:
        """Parse speech input into exact shell command string."""
        clean_text = speech_text.lower().strip()
        matched_cmd = VOICE_COMMAND_ALIASES.get(clean_text, speech_text)

        is_destructive = any(kw in matched_cmd.split() for kw in DESTRUCTIVE_KEYWORDS)

        return {
            "original_speech": speech_text,
            "target_command": matched_cmd,
            "is_destructive": is_destructive,
            "requires_confirmation": is_destructive
        }

    def execute_command(self, command_str: str, purpose: str = "Voice Command") -> Dict[str, Any]:
        """Execute command safely and record audit log in database."""
        try:
            res = subprocess.run(command_str, shell=True, capture_output=True, text=True, timeout=10)
            status = "executed" if res.returncode == 0 else "failed"
            output = res.stdout or res.stderr or "Command executed successfully."

            rec = {
                "command": command_str,
                "purpose": purpose,
                "status": status,
                "output": output,
                "executed_at": datetime.now().isoformat()
            }
            self.command_history.append(rec)

            if self.db:
                from database.models import CommandLog
                log = CommandLog(command=command_str, purpose=purpose, status=status)
                self.db.log_command(log)

            return {"success": res.returncode == 0, "output": output, "record": rec}
        except Exception as e:
            return {"success": False, "error": str(e), "output": f"Execution Error: {str(e)}"}
