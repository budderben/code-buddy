# How to Use code-Buddy 🐾🤖

Welcome to **code-Buddy**, your local-first, AI-powered Linux Desktop Companion! This guide covers all the features, controls, and capabilities of code-Buddy to help you boost productivity, manage study sessions, run local AI models, and automate Linux desktop tasks safely.

---

## 📋 Table of Contents

1. [Quick Start & Installation](#1-quick-start--installation)
2. [System Tray & Application Control](#2-system-tray--application-control)
3. [🐾 Floating Desktop Pet Window](#3--floating-desktop-pet-window)
4. [💬 AI Assistant Chat Window](#4--ai-assistant-chat-window)
5. [📊 Desktop Dashboard & Focus Suite](#5--desktop-dashboard--focus-suite)
   - [System Performance Monitor](#system-performance-monitor)
   - [ADHD Focus Pomodoro Timer & XP System](#adhd-focus-pomodoro-timer--xp-system)
   - [Tasks & Daily Goals Checklist](#tasks--daily-goals-checklist)
   - [Spaced Repetition Flashcards](#spaced-repetition-flashcards)
6. [🔒 Linux Desktop Automation & Security](#6--linux-desktop-automation--security)
7. [🎤 Voice & Text-to-Speech (TTS)](#7--voice--text-to-speech-tts)
8. [🔌 Dynamic Plugin System](#8--dynamic-plugin-system)
9. [⚙️ Settings & Database Management](#9--settings--database-management)
10. [💡 Tips & Troubleshooting](#10--tips--troubleshooting)

---

## 1. Quick Start & Installation

### System Prerequisites
- **OS**: Linux (KDE Plasma, GNOME, XFCE, or i3/Sway window managers)
- **Python**: Python 3.12 or higher
- **Local AI Engine**: [Ollama](https://ollama.com) installed and running locally (optional, but recommended for AI chat)

### Installation Steps

1. Clone the repository and navigate to the project directory:
   ```bash
   git clone https://github.com/your-username/code-Buddy.git
   cd code-Buddy
   ```

2. Run the automated setup script to set up Python virtual environment and dependencies:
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

Upon startup, code-Buddy runs quietly in your Linux taskbar/system tray with a custom vector tray icon and displays a welcome toast notification.

### System Tray Options
Right-clicking the tray icon opens the main control menu:

| Option | Description |
| :--- | :--- |
| **🐾 Show Desktop Pet** | Brings the desktop pet window to focus on screen |
| **💬 Open AI Assistant** | Launches the main AI chat window |
| **📊 Open Dashboard** | Opens the focus, tasks, flashcards & performance overlay |
| **⚙️ Settings** | Opens application preferences and database backup tools |
| **❌ Quit code-Buddy** | Gracefully shuts down code-Buddy |

---

## 3. 🐾 Floating Desktop Pet Window

The Desktop Pet is your interactive, translucent AI companion that floats above desktop windows.

### Interactive Features & Controls

* **Left-Click & Drag**: Click and hold anywhere on the pet to reposition it on your screen. The pet temporarily switches to an `Excited` mood while dragged!
* **Real-Time Cursor Pupil Tracking**: The pet's glowing vector pupils follow your mouse cursor smoothly across the desktop.
* **Physics & Desktop Roaming**: Equipped with screen boundary collisions, friction damping, natural blinking (every ~4s), and random behaviors (roaming, looking around, sitting, waving every ~8s).
* **Speech Bubbles**: Displays interactive speech notifications, encouragement, and reminders near the pet window.

### Pet Context Menu (Right-Click)
Right-clicking directly on the desktop pet window opens quick actions:

* **💬 Open AI Assistant**: Opens the AI Chat window.
* **📊 Open Desktop Dashboard**: Opens the Dashboard window.
* **✨ Toggle Follow Mouse**: When enabled, Buddy floats dynamically towards your cursor as you work.
* **🎭 Mood Selector**: Manually force Buddy into specific visual states:
  - `Happy`: Default friendly state with smiling eyes.
  - `Coding`: Focused tech mood with glowing green code pupils.
  - `Studying`: Concentrating state for study blocks.
  - `Curious`: Wide-eyed inquisitive state.
  - `Excited`: Energetic bouncing state.
  - `Sleeping`: Resting state with closed eyelids.
  - `Celebrating`: Joyful state with celebration speech bubble.
* **⚙️ Settings**: Opens the main preferences dialog.

---

## 4. 💬 AI Assistant Chat Window

The AI Assistant is a feature-rich, local-first chat interface powered by Ollama.

### Key Capabilities

- **Local Ollama Integration**: Connects locally (`http://localhost:11434`) with zero data leaving your machine.
- **Multi-Model Selector**: Switch between installed Ollama models (`qwen2.5`, `llama3`, `gemma2`, `mistral`) via the model dropdown menu.
- **Streaming LLM Responses**: Real-time token streaming with async threading for fast response times.
- **Temperature Slider**: Adjust response creativity (0.0 = deterministic/precise, 1.0 = creative/expressive).
- **Token Counter**: Real-time tracking of token counts generated per assistant response.
- **Markdown & Code Highlighting**: Full Markdown rendering, GFM tables, and Pygments code syntax highlighting.
- **Semantic Memory Context**: Automatically searches past interactions and user history to personalize responses.

### Managing Conversations

- **➕ New Conversation**: Creates a fresh conversation context with auto-generated titles based on your initial prompt.
- **🔍 Conversation Search**: Filter past conversation history in real time using the search bar in the sidebar.
- **🔄 Regenerate Response**: Re-runs the last prompt to get an alternative completion from the AI.
- **📥 Export / 📤 Import**: Save chat conversations as `.json` files or restore previous export files.

---

## 5. 📊 Desktop Dashboard & Focus Suite

Access the Dashboard from the desktop pet menu or system tray menu. It combines system stats with ADHD-friendly focus tools.

### System Performance Monitor
Located on the left panel, displaying real-time system metrics refreshed every 2 seconds via `psutil`:
- **CPU Usage**: Real-time percentage load bar.
- **RAM Usage**: Virtual memory consumption percentage.
- **Disk Usage**: Root filesystem capacity usage percentage.

### ADHD Focus Pomodoro Timer & XP System
A gamified focus timer designed to maintain productivity momentum:
- **Timer Modes**: Standard 25-minute Pomodoro study cycles, 5-minute short breaks, and 15-minute long breaks.
- **Controls**: ▶ Start, ⏸ Pause, 🔄 Reset buttons with real-time countdown display (`mm:ss`).
- **XP & Level Progression**: Earn +50 XP per completed focus session! Watch your level badge (`Lvl 1`, `Lvl 2`, etc.) and progress bar update in real time.

### Tasks & Daily Goals Checklist
Located in the **📋 Tasks & Daily Goals** tab:
- **Add Tasks**: Type a goal or task into the input line and press `Enter` or click `➕ Add`.
- **Toggle Completion**: Check off completed items to persist task state in SQLite database.

### Spaced Repetition Flashcards
Located in the **🎴 Spaced Flashcards** tab:
- **Leitner 5-Box Spaced Repetition System**: Automatically calculates optimal next-review dates based on performance.
- **Review Flow**:
  1. Click **👁️ Show Answer** to reveal the answer card.
  2. Click **✅ Remembered (+15 XP)** if you answered correctly (promotes card to higher box & awards XP).
  3. Click **❌ Forgot** if you missed the answer (resets card back to Box 1 for frequent review).

---

## 6. 🔒 Linux Desktop Automation & Security

code-Buddy includes built-in system management scripts, real-time query helpers, and safe command execution utilities.

### System Control Features (`SystemControl`)
- **Master Volume**: Query (`get_volume()`) or adjust (`set_volume()`) system master audio output percentage (`amixer` / `pactl`).
- **Screen Brightness**: Query (`get_brightness()`) or adjust (`set_brightness()`) display brightness percentage (`brightnessctl`).
- **Desktop Environment Detection**: Automatically identifies active Linux desktop environment (`KDE`, `GNOME`, `XFCE`, `i3`, etc.).
- **Session Locking & Suspend**: Instantly lock session (`loginctl lock-session`) or suspend system (`systemctl suspend`).
- **Screen Capture**: Fullscreen desktop screenshots (`ScreenshotTool.capture_fullscreen()`) saved to `assets/captures/`.
- **Clipboard & App Launcher**: Read/write system clipboard text and launch desktop applications.

### Mandatory Security Confirmation (`TerminalRunner`)
To prevent unauthorized or unexpected command execution:
- **Security Modal Popup**: Every automated shell execution triggers a non-dismissible confirmation modal detailing the exact command string and declared purpose.
- **User Authorization**: Commands only execute when you explicitly click **Yes**.
- **Audit Logging**: All command execution attempts (`executed`, `rejected`, `failed`) are permanently logged into SQLite (`CommandLog`).

---

## 7. 🎤 Voice & Text-to-Speech (TTS)

code-Buddy includes a full asynchronous voice manager (`VoiceManager`):
- **Asynchronous Speech Synthesis**: Speaks text asynchronously using `espeak-ng` or `piper` without blocking the GUI main thread.
- **Voice Control Plugin**: Access speech synthesis testing and live microphone listening toggle via the **Voice Assistant Plugin** (`voice_plugin.py`).
- **Speech Bubble Audio Integration**: Speech bubble messages and AI responses can be spoken aloud when TTS mode is toggled on.

---

## 8. 🔌 Dynamic Plugin System & Included Plugins

code-Buddy features a dynamic plugin architecture (`PluginManager`):
- **Automatic Plugin Discovery**: Automatically scans the `plugins/` directory on startup for `*_plugin.py` modules.
- **Dashboard Integration**: Loaded plugin widgets automatically appear in the **🔌 Plugins & Extensions** tab in the Desktop Dashboard overlay.
- **Context Injection**: Plugins receive direct access to database managers (`db`), desktop pet objects (`pet`), and voice managers (`voice`).

### Included Active Plugins

| Plugin Name | File | Description |
| :--- | :--- | :--- |
| **Voice Assistant Plugin** | `plugins/voice_plugin.py` | UI controls for testing TTS speech and toggling mic listening |
| **Linux System Automation Plugin** | `plugins/automation_plugin.py` | Interactive Volume/Brightness sliders, 1-click Screenshot tool, & Session Lock |
| **Security Audit Log Plugin** | `plugins/security_audit_plugin.py` | Live audit table displaying command logs, authorization decisions, & timestamps |

---

## 9. ⚙️ Settings & Database Management

Access settings via the pet context menu, system tray, or dashboard.

### Settings Tabs

1. **🎨 General**:
   - **UI Theme**: Switch between `Dark Glass (Default)` and `Light Mode`.
   - **Always on Top**: Keep the desktop pet above all open desktop windows.
   - **Startup**: Configure auto-launch on Linux session startup.
2. **🤖 AI & Models**:
   - **Ollama Server URL**: Customize host endpoint (default: `http://localhost:11434`).
   - **Default Model**: Specify default startup LLM model (e.g., `qwen2.5:latest`).
3. **🎤 Voice & Audio**:
   - **Enable TTS**: Toggle text-to-speech voice responses on/off.
   - **TTS Speech Engine**: Select between `espeak-ng (Fast)` and `piper (Neural TTS)`.
4. **🔌 Plugins**:
   - View list of all active loaded plugins and their descriptions.
5. **🔒 Backup & Privacy**:
   - **100% Local & Private**: No telemetry, no cloud logging, no background analytics.
   - **💾 Backup Database**: Save a full copy of your SQLite database (`code_buddy.db`) to a location of your choice.
   - **📂 Restore Database**: Restore chat logs, tasks, flashcards, and settings from a previously saved backup file.


---

## 10. 💡 Tips & Troubleshooting

- **Ollama Not Responding?**
  Ensure Ollama is running in your terminal (`ollama serve`) and that you have pulled at least one model:
  ```bash
  ollama pull qwen2.5:latest
  ```
- **Pet Disappeared off-screen?**
  Right-click the system tray icon and select **🐾 Show Desktop Pet** to reset its position to the bottom right screen corner.
- **Running Tests**:
  You can run the unit test suite at any time to verify system integrity:
  ```bash
  python3 -m unittest discover -s tests/
  ```

---

## 11. 🚀 Advanced Productivity & AI Feature Modules

### 1. OCR (Optical Character Recognition)
- Extract text from PNG, JPG, BMP, TIFF, PDF images, screenshots, and system clipboard.
- Supports multi-language recognition, formatting preservation, text search, and export to TXT, Markdown, PDF, or JSON.

### 2. AI PDF Summarization
- Local PDF parsing with Executive, Bullet, Key concepts, Action items, and Exam revision summary styles.
- Auto-generates Leitner flashcards directly into the study database.

### 3. Local Document Search
- Semantic & keyword search engine across PDF, DOCX, TXT, MD, HTML, CSV, JSON, and source code files.
- Features folder indexing, previews, and duplicate document detection.

### 4. AI Image Captioning & Vision
- Local visual understanding: Describe image, detect objects, identify UI elements, explain diagrams/charts, and generate Alt Text.

### 5. Productivity Calendar
- Local event manager with daily agenda, deadlines, study schedule, countdown timers, and proactive desktop pet reminders.

### 6. Email Assistant
- Email digest summarizer with priority ranking, meeting/deadline extraction, and suggested quick replies.

### 7. Docker Control Center
- Real-time container monitoring, status badges, start/stop/restart actions, log streaming, and local image listing.

### 8. GitHub Productivity Integration
- Repository browser, Issue & PR summaries, and local Git command execution (status, commit, push, pull, branch).

### 9. Local Code Intelligence Indexer
- Indexes symbols (classes, functions, methods) across Python, PHP, JS, TS, HTML, CSS, C, C++, Java, Rust, and Go codebases.
- Provides AI code explanations and symbol lookup.

### 10. Voice-Controlled Terminal
- Spoken/typed command parser with safety modals for destructive commands (`rm`, `drop`) and dedicated terminal output console.

### 11. AI & Procedural Wallpapers
- Renders HD wallpapers for Coding, Cyberpunk, Nature, Minimalist, and Anime themes. Sets Linux system wallpaper via `feh` / `gsettings`.

### 12. Daily Motivational Messages
- Non-repetitive quotes across Coding, Studying, Health, Focus, and Mindfulness. Sends encouragement speech bubbles to pet.

### 13. Multi-Character Companions
- 9 distinct companions: Robot (code-Buddy), Cat (Milo), Dog (Barkley), Fox (Vixen), Penguin (Pingu), Owl (Athena), Dragon (Ignis), Chibi Programmer (Linus), and Floating AI Orb (Aether).

### 14. Character Customization & Community Packs
- Customize name, voice, color palette, hats, glasses, accessories, and speeds. Import/export community character `.zip` packs.

### 15. Seasonal & Holiday Animation Engine
- Dynamic ambient particle effects: Spring flowers, Summer sunshine, Autumn falling leaves, Winter falling snow, and holiday costumes.

### 16. Gamification & Achievements
- Track 15+ achievements, level progression, XP rewards, and shareable achievement cards.

### 17. Theme & Plugin Marketplace
- Downloadable catalog for Themes, Characters, Plugins, and Wallpapers with SHA-256 digital signature verification and 1-click installation.

---

*Thank you for using **code-Buddy**! Happy coding & studying! 🐾🤖*

