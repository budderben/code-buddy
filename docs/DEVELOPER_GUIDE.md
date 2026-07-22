# code-Buddy Developer Guide

## Architecture Overview

code-Buddy follows a clean, decoupled PySide6 (Qt) architecture with strict separation between GUI views, SQLite database persistence, background threads, and automation tools.

```
code-Buddy/
├── main.py                    # Entry point & QApplication setup
├── database/                  # SQLite models & DB manager
├── gui/                       # PySide6 windows & pet renderer
│   ├── chat/                  # AI chat interface
│   ├── desktop_pet/           # Translucent floating pet & physics
│   ├── widgets/               # Resource dials & dashboard overlay
│   ├── settings/              # Preferences dialog
│   └── notifications/         # Toast widgets
├── ai/                        # Ollama client, semantic memory & study engines
├── automation/                # System controls & safe terminal execution
├── voice/                     # Whisper STT & Piper TTS handlers
├── plugins/                   # Plugin base & dynamic loader
└── tests/                     # Unit test suite
```

---

## Running Unit Tests

Run the full test suite using Python's built-in `unittest` runner:

```bash
python3 -m unittest discover -s tests/
```

---

## Contributing Guidelines
1. Adhere to **SOLID principles** and PEP 8 style guides.
2. Keep UI background operations off the main Qt looper thread using `QThread` or `QRunnable`.
3. Require mandatory visual UI confirmation dialogs before executing any shell command.
