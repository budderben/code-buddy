# How to Use code-Buddy

Welcome to **code-Buddy**, your local-first, AI-powered Linux Desktop Companion and Study Suite! This guide covers all the features, controls, and capabilities of code-Buddy to help you boost productivity, manage spaced-repetition study sessions, run local AI models via Ollama, and automate Linux desktop workflows securely.

---

## Table of Contents

1. [Quick Start & Installation](#1-quick-start--installation)
2. [System Tray & Application Control](#2-system-tray--application-control)
3. [Floating Desktop Pet Window](#3-floating-desktop-pet-window)
4. [AI Assistant Chat Window](#4-ai-assistant-chat-window)
5. [Desktop Dashboard & Focus Suite](#5-desktop-dashboard--focus-suite)
   - [System Performance Monitor](#system-performance-monitor)
   - [ADHD Focus Pomodoro Timer & XP System](#adhd-focus-pomodoro-timer--xp-system)
   - [Tasks & Daily Goals Checklist](#tasks--daily-goals-checklist)
   - [Spaced Repetition Flashcards & Leitner Box System](#spaced-repetition-flashcards--leitner-box-system)
6. [AI Feature Suite](#6-ai-feature-suite)
   - [AI PDF Summarization & 3-Tier Extraction](#ai-pdf-summarization--3-tier-extraction)
   - [Optical Character Recognition (OCR)](#optical-character-recognition-ocr)
   - [Local Document & Semantic Search](#local-document--semantic-search)
   - [AI Image Understanding & Vision](#ai-image-understanding--vision)
7. [Developer & Automation Tools](#7-developer--automation-tools)
   - [Docker Control Center](#docker-control-center)
   - [GitHub Workspace & Copilot Integration](#github-workspace--copilot-integration)
   - [Local Code Intelligence Indexer](#local-code-intelligence-indexer)
   - [Voice-Controlled Terminal & Safety Confirmation](#voice-controlled-terminal--safety-confirmation)
8. [Personalization & Gamification](#8-personalization--gamification)
   - [AI & Procedural Wallpaper Generator](#ai--procedural-wallpaper-generator)
   - [Multi-Character Companions & Customizer](#multi-character-companions--customizer)
   - [Seasonal Animation Engine](#seasonal-animation-engine)
   - [Badges & Achievements System](#badges--achievements-system)
   - [Theme & Extension Marketplace](#theme--extension-marketplace)
9. [Linux Desktop Automation & Security](#9-linux-desktop-automation--security)
10. [Voice & Text-to-Speech (TTS)](#10-voice--text-to-speech-tts)
11. [Dynamic Plugin System](#11-dynamic-plugin-system)
12. [Settings & Database Management](#12-settings--database-management)
13. [Troubleshooting & Testing](#13-troubleshooting--testing)

---

## 1. Quick Start & Installation

### System Prerequisites
- **OS**: Linux (KDE Plasma, GNOME, XFCE, i3, Sway, etc.)
- **Python**: Python 3.12 or higher
- **Local AI Engine**: [Ollama](https://ollama.com) installed and running locally (`ollama serve`) for AI chat and summarization
- **Optional Tools**: `poppler-utils` (`pdftotext`) and `tesseract-ocr` for enhanced PDF decompressing and OCR text parsing

### Installation Steps

1. Clone the repository and navigate to the project directory:
   ```bash
   git clone https://github.com/your-username/code-Buddy.git
   cd code-Buddy
   ```

2. Run the automated setup script to set up the Python virtual environment and install all dependencies:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. Activate the virtual environment and start code-Buddy:
   ```bash
   source venv/bin/activate
   python3 main.py
   ```

---

## 2. System Tray & Application Control

Upon startup, code-Buddy runs quietly in your Linux taskbar/system tray with a native Qt system tray icon and displays welcome toast notifications.

### System Tray Options
Right-clicking the system tray icon opens the main control menu:

| Option | Description |
| :--- | :--- |
| **Show Desktop Pet** | Brings the floating desktop pet window to focus on screen |
| **Open AI Assistant** | Launches the main AI Chat window |
| **Open Dashboard** | Opens the focus, tasks, flashcards, AI tools & performance overlay |
| **Settings** | Opens application preferences and database backup tools |
| **Quit code-Buddy** | Gracefully shuts down code-Buddy |

---

## 3. Floating Desktop Pet Window

The Desktop Pet is your interactive, translucent AI companion that floats above desktop windows.

### Interactive Features & Controls

- **Left-Click & Drag**: Click and hold anywhere on the pet to reposition it on your screen.
- **Real-Time Cursor Pupil Tracking**: The pet's glowing pupils follow your mouse cursor smoothly across the desktop.
- **Physics & Desktop Roaming**: Equipped with screen boundary collisions, friction damping, natural blinking, and random roaming behaviors.
- **Speech Bubbles**: Displays interactive speech notifications, encouragement, study reminders, and motivational quotes.

### Pet Context Menu (Right-Click)

- **Open AI Assistant**: Opens the AI Chat window.
- **Open Desktop Dashboard**: Opens the Desktop Dashboard window.
- **Toggle Follow Mouse**: When enabled, Buddy floats dynamically towards your cursor as you work.
- **Mood Selector**: Manually switch Buddy between visual states (`Happy`, `Coding`, `Studying`, `Curious`, `Excited`, `Sleeping`, `Celebrating`).
- **Settings**: Opens the main preferences dialog.

---

## 4. AI Assistant Chat Window

The AI Assistant provides a local-first chat interface powered by Ollama.

### Key Capabilities

- **Local Ollama Integration**: Connects locally (`http://localhost:11434`) with zero data leaving your machine.
- **Multi-Model Selector**: Switch between installed Ollama models (`qwen2.5`, `llama3`, `gemma2`, `mistral`) via the model dropdown.
- **Streaming LLM Responses**: Real-time token streaming with async worker threads for fast response times.
- **Temperature Slider**: Adjust response creativity (0.0 = deterministic, 1.0 = creative).
- **Token Counter**: Real-time tracking of token counts generated per assistant response.
- **Markdown & Code Syntax Highlighting**: Full GFM Markdown rendering with Pygments syntax highlighting.
- **Semantic Memory Context**: Automatically searches past interactions and user history to personalize responses.

### Managing Conversations

- **New Conversation**: Creates a fresh conversation context with auto-generated titles based on your initial prompt.
- **Conversation Search**: Filter past conversation history in real time using the search bar in the sidebar.
- **Regenerate Response**: Re-runs the last prompt to get an alternative completion from the AI.
- **Export / Import**: Save chat conversations as `.json` files or restore previous export files.

---

## 5. Desktop Dashboard & Focus Suite

Access the Dashboard from the desktop pet menu or system tray menu. It combines system stats with ADHD-friendly focus tools and study utilities.

### System Performance Monitor
Located on the left panel, displaying real-time system metrics refreshed every 2 seconds via `psutil`:
- **CPU Usage**: Real-time percentage load bar.
- **RAM Usage**: Virtual memory consumption percentage.
- **Disk Usage**: Root filesystem capacity usage percentage.

### ADHD Focus Pomodoro Timer & XP System
- **Timer Modes**: Standard 25-minute Pomodoro study cycles, 5-minute short breaks, and 15-minute long breaks.
- **Controls**: Start, Pause, Reset buttons with real-time countdown display (`mm:ss`).
- **XP & Level Progression**: Earn +50 XP per completed focus session! Watch your level badge and progress bar update in real time.

### Tasks & Daily Goals Checklist
Located in the **Tasks & Goals** tab:
- **Add Tasks**: Type a goal or task into the input line and click **Add Task**.
- **Toggle Completion**: Check off completed items to persist task state in the SQLite database.

### Spaced Repetition Flashcards & Leitner Box System
Located in the **Flashcards** tab:
- **Leitner 5-Box Spaced Repetition Engine**: Automatically calculates optimal next-review dates based on card review performance (Boxes 1 through 5).
- **Practice All Mode**: Review all active cards across decks or target specific decks.
- **Review Flow**:
  1. Click **Show Answer** to reveal the answer card.
  2. Click **Remembered (+15 XP)** if answered correctly (promotes card to higher box & awards XP).
  3. Click **Forgot** if missed (resets card back to Box 1 for frequent review).
- **Card Management**: Create custom flashcards, manage decks, reset review progress, or delete cards. Automated database corruption purges ensure no binary junk cards remain.

---

## 6. AI Feature Suite

### AI PDF Summarization & 3-Tier Extraction
Located in the **PDF Summary** tab:
- **3-Tier PDF Text Extractor**: Combines Python libraries (`pypdf`, `PyPDF2`, `fitz`, `pdfplumber`), system `/bin/pdftotext`, and pure Python FlateDecode stream decompressors to extract clean text without binary noise or gibberish.
- **Summary Styles**: Executive Summary, Bullet Summary, Key Concepts & Definitions, Action Items, and Exam Revision Notes.
- **Auto Flashcard Generation**: Parses key concepts into Leitner flashcards directly added to your study database.

### Optical Character Recognition (OCR)
Located in the **OCR** tab:
- Extract text from PNG, JPG, BMP, TIFF, PDF images, screenshots, and system clipboard.
- Multi-language recognition, text filtering, and export to TXT, Markdown (.md), JSON, or PDF.

### Local Document & Semantic Search
Located in the **Search** tab:
- Semantic & keyword search engine across PDF, DOCX, TXT, MD, HTML, CSV, JSON, and source code files.
- Features folder indexing, file previews, and duplicate document detection.

### AI Image Understanding & Vision
Located in the **Image Captioning** tab:
- Local visual understanding: Describe image, detect objects, identify UI elements, explain diagrams/charts, and generate Alt Text.

---

## 7. Developer & Automation Tools

### Docker Control Center
Located in the **Docker** tab:
- Real-time container monitoring, status badges, start/stop/restart actions, log streaming, and local image listing.

### GitHub Workspace & Copilot Integration
Located in the **GitHub** tab:
- Repository browser, Issue & PR summaries, and local Git command execution (clone, commit, push, pull, branch).

### Local Code Intelligence Indexer
Located in the **Code Indexer** tab:
- Indexes symbols (classes, functions, methods) across Python, JS, TS, HTML, CSS, C, C++, Java, Rust, and Go codebases.
- Provides AI code explanations and symbol lookup.

### Voice-Controlled Terminal & Safety Confirmation
Located in the **Voice Terminal** tab:
- Spoken and typed shell command operator with safety confirmation modals for destructive operations and dedicated console output display.

---

## 8. Personalization & Gamification

### AI & Procedural Wallpaper Generator
Located in the **Wallpaper** tab:
- Renders HD wallpapers for Coding, Cyberpunk, Nature, Minimalist, and Anime themes. Sets Linux desktop wallpaper via system tools (`feh` / `gsettings`).

### Multi-Character Companions & Customizer
Located in the **Character Customizer** tab:
- Switch between 9 distinct companions: Robot (code-Buddy), Cat (Milo), Dog (Barkley), Fox (Vixen), Penguin (Pingu), Owl (Athena), Dragon (Ignis), Chibi Programmer (Linus), and Floating AI Orb (Aether).
- Customize colors, hats, glasses, accessories, and speeds.

### Seasonal Animation Engine
Located in the **Seasonal** tab:
- Dynamic ambient particle effects: Spring flowers, Summer sunshine, Autumn falling leaves, Winter falling snow, and holiday costumes.

### Badges & Achievements System
Located in the **Achievements** tab:
- Track 15+ achievements, level progression, XP rewards, and shareable achievement cards.

### Theme & Extension Marketplace
Located in the **Marketplace** tab:
- Catalog for Themes, Characters, Plugins, and Wallpapers with SHA-256 digital signature verification and 1-click installation.

---

## 9. Linux Desktop Automation & Security

code-Buddy includes built-in system management scripts, real-time query helpers, and safe command execution utilities.

### System Control Features (`SystemControl`)
- **Master Volume**: Query or adjust system master audio output percentage (`amixer` / `pactl`).
- **Screen Brightness**: Query or adjust display brightness percentage (`brightnessctl`).
- **Session Locking & Suspend**: Instantly lock session (`loginctl lock-session`) or suspend system (`systemctl suspend`).
- **Screen Capture**: Desktop screenshots saved to `assets/captures/`.

### Mandatory Security Confirmation (`TerminalRunner`)
- **Security Modal Popup**: Automated shell executions trigger a confirmation modal detailing the command string and declared purpose.
- **Audit Logging**: All command execution attempts (`executed`, `rejected`, `failed`) are logged into SQLite (`CommandLog`).

---

## 10. Voice & Text-to-Speech (TTS)

- **Asynchronous Speech Synthesis**: Speaks text using `espeak-ng` or `piper` without blocking the main GUI thread.
- **Voice Assistant Plugin**: Access speech synthesis testing and live microphone toggling via the Voice Assistant Plugin.

---

## 11. Dynamic Plugin System

- **Automatic Plugin Discovery**: Automatically scans the `plugins/` directory on startup for `*_plugin.py` modules.
- **Dashboard Integration**: Active plugin widgets automatically appear in the Desktop Dashboard overlay.

---

## 12. Settings & Database Management

Access settings via the pet context menu, system tray, or dashboard:

- **General**: Theme selection, Always-on-top toggle, startup configuration.
- **AI & Models**: Custom Ollama server URL (`http://localhost:11434`) and default LLM model selection.
- **Voice & Audio**: TTS toggling and speech engine selector (`espeak-ng` or `piper`).
- **Plugins**: View and toggle active loaded plugins.
- **Backup & Privacy**: 100% local operation. Backup and restore your SQLite database (`code_buddy.db`).

---

## 13. Troubleshooting & Testing

- **Ollama Not Responding?**
  Ensure Ollama is running in your terminal (`ollama serve`) and pull a model:
  ```bash
  ollama pull qwen2.5:latest
  ```
- **Pet Disappeared off-screen?**
  Right-click the system tray icon and select **Show Desktop Pet** to reset its position.
- **Running Automated Unit Tests**:
  ```bash
  PYTHONPATH=. python3 tests/test_db.py
  PYTHONPATH=. python3 tests/test_ai_modules.py
  ```

---

*Thank you for using **code-Buddy**! Happy coding & studying!*
