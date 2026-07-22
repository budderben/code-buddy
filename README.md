# code-Buddy 🐾🤖

An open-source, AI-powered Linux Desktop Companion that combines a customizable floating desktop pet, a local AI assistant, a Linux automation suite, and an ADHD-friendly focus study companion into a unified application.

![License](https://img.shields.io/badge/License-MIT-purple.svg)
![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)
![GUI](https://img.shields.io/badge/GUI-PySide6%20%28Qt%29-green.svg)
![Local AI](https://img.shields.io/badge/AI-Ollama-orange.svg)

---

## Key Features

- **🐾 Interactive Desktop Pet**: Floating, frameless, translucent pet window with screen physics, desktop roaming, mouse pupil tracking, speech bubbles, and customizable moods.
- **💬 Local AI Assistant**: Connects to local Ollama API (`qwen2.5`, `llama3`, `gemma2`, `mistral`). Supports streaming text, markdown syntax highlighting, memory context retrieval, token counters, and import/export.
- **🎯 ADHD Study Companion**: Pomodoro timers, XP level progression, Leitner spaced repetition flashcards, daily/weekly goal checklists, and encouraging messages.
- **💻 Linux Automation**: Control volume, screen brightness, session locking, clipboard, and screenshots. Mandatory UI confirmation modals prevent accidental command execution.
- **🔌 Dynamic Plugin Architecture**: Extensible Python plugin framework for building custom widgets and extensions.
- **🔒 100% Local & Private**: Zero telemetry, no hidden external calls, fully offline ready.

---

## Quick Installation

```bash
# Clone repository
git clone https://github.com/your-username/code-Buddy.git
cd code-Buddy

# Run automated environment setup
chmod +x setup.sh
./setup.sh

# Activate virtual environment & launch code-Buddy
source venv/bin/activate
python3 main.py
```

---

## Running Tests

```bash
python3 -m unittest discover -s tests/
```

---

## Project Structure

```
code-Buddy/
├── main.py                    # Application Entrypoint
├── requirements.txt           # PIP dependencies
├── setup.sh                   # Automated setup script
├── assets/                    # Static animations, icons, sounds
├── database/                  # SQLite storage & models
├── gui/                       # PySide6 desktop pet, chat, widgets & settings
├── ai/                        # Ollama chat engine, semantic memory, ADHD study tools
├── automation/                # Safe Linux terminal runner & system controls
├── voice/                     # Whisper STT & Piper TTS handlers
├── plugins/                   # Dynamic plugin manager & examples
├── tests/                     # Unit test suite
└── docs/                      # Documentation suite
```

---

## License

This project is licensed under the [MIT License](LICENSE).
