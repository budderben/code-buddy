# code-Buddy User Guide

## Introduction
**code-Buddy** is a local-first, privacy-focused Linux desktop companion that combines a floating desktop pet, local Ollama AI assistant, Linux desktop automation, and an ADHD-friendly focus study companion.

---

## Installation & Running

### Prerequisites
- Python 3.12+
- Linux (KDE Plasma, GNOME, XFCE, or i3/Sway)
- [Ollama](https://ollama.com) (optional, for local LLM responses)

### Quick Start
```bash
git clone https://github.com/your-username/code-Buddy.git
cd code-Buddy
chmod +x setup.sh
./setup.sh

source venv/bin/activate
python3 main.py
```

---

## Core Features

### 🐾 Floating Desktop Pet
- **Dragging**: Click and drag the pet anywhere on screen.
- **Mouse Tracking**: The pet's glowing vector pupils follow your mouse cursor in real time.
- **Moods**: Right-click the pet to switch moods (`Happy`, `Coding`, `Studying`, `Curious`, `Excited`, `Sleeping`, `Celebrating`).
- **Follow Mouse Mode**: Right-click -> *Toggle Follow Mouse* to have Buddy float near your active cursor.
- **Speech Bubbles**: Displays helpful prompts, encouragements, and typing text.

### 💬 AI Assistant Chat
- Connects automatically to local **Ollama** (`http://localhost:11434`).
- Supports Qwen, Llama, Gemma, and Mistral models.
- **Markdown & Code Rendering**: Code blocks highlighted via Pygments.
- **Token Counter & Temperature Slider**: Fine-tune creative parameters.
- **Import / Export**: Save chat sessions to JSON.

### 🎯 ADHD Study Companion
- **Pomodoro Focus Timer**: 25-minute study cycles, 5-minute short breaks, 15-minute long breaks.
- **XP & Level Gamification**: Earn XP for completed focus sessions and flashcard reviews.
- **Spaced Repetition Flashcards**: 5-Box Leitner review system that calculates optimal review dates.
- **Encouragement Engine**: Non-judgmental reminders and motivational messages.

### 🔒 Linux Automation & Security
- System controls for volume, screen brightness, session locking, and clipboard.
- **Confirmation Dialog**: Any shell command triggers an interactive security popup displaying the command string and warning before execution.
