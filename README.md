# JARVIS AI Assistant

A complete local AI assistant for Windows, inspired by Iron Man's JARVIS. Built with Ollama, featuring voice control, vision capabilities, smart home integration, and more.

## 🧠 Architecture

```
USER INPUT (Voice/Text/GUI/Telegram)
  ↓
Wake Word Detection (openwakeword)
  ↓
Speech-to-Text (faster-whisper)
  ↓
Intent Parser (Regex + AI)
  ↓
Multi-Agent System (LangGraph)
  ├→ Planner (Step-by-step planning)
  ├→ Executor (Action execution)
  └→ Critic (Validation)
  ↓
Tools Layer:
   - Desktop Control (pyautogui)
   - Browser Automation (Playwright)
   - File System (workspace)
   - Vision (OpenCV, YOLO, MediaPipe)
   - Smart Home (Home Assistant)
  ↓
Memory System:
   - SQLite (short-term)
   - ChromaDB (vector/long-term)
  ↓
Voice Output (edge-tts + pyttsx3 fallback)
  ↓
GUI Dashboard (PyQt5 Iron Man theme)
```

## ✨ Features

### Core Capabilities

- **AI Brain**: Local LLM via Ollama (llama3 model)
- **Wake Word**: "Hey Jarvis" detection with openwakeword
- **Speech-to-Text**: faster-whisper (NO pyaudio required)
- **Voice Output**: edge-tts primary, pyttsx3 fallback
- **Multi-Agent Planning**: LangGraph for complex tasks
- **Desktop Control**: Keyboard, mouse, application automation
- **Browser Automation**: Playwright for web control
- **File System**: Workspace-based file operations
- **Vision**: Face recognition, object detection, emotion, gestures, OCR
- **Smart Home**: Home Assistant integration
- **Telegram Bot**: Remote control via Telegram
- **GUI Dashboard**: PyQt5 Iron Man dark theme

### Safety Features

- No destructive actions without confirmation
- Workspace-restricted file operations
- Graceful fallback for missing dependencies
- UTF-8 logging for Mongolian language support

## 📦 Project Structure

```
jarvis_v2/
├── main.py                          # Main entry point
├── config.py                        # Configuration
├── requirements.txt                 # Dependencies
├── voice/                           # Voice modules
│   ├── tts.py                      # Text-to-speech
│   ├── stt.py                      # Speech-to-text
│   └── wake_word.py                # Wake word detection
├── brain/                           # AI & Memory
│   ├── ollama_client.py            # Ollama API
│   ├── memory.py                   # SQLite memory
│   └── vector_memory.py            # ChromaDB vector memory
├── agent/                           # Multi-agent system
│   ├── intent_parser.py            # Intent parsing
│   ├── executor.py                 # Action execution
│   ├── planner.py                  # Task planning
│   └── critic.py                   # Validation
├── control/                         # Control modules
│   ├── desktop.py                  # Desktop automation
│   ├── browser.py                  # Browser automation
│   └── files.py                    # File operations
├── vision/                          # Vision modules
│   ├── camera.py                   # Camera control
│   ├── face_recognition_module.py  # Face recognition
│   ├── object_detection.py         # YOLO detection
│   ├── emotion.py                  # Emotion detection
│   ├── gesture.py                  # Gesture recognition
│   ├── motion.py                   # Motion detection
│   └── ocr.py                      # OCR
├── smart_home/                      # Smart home
│   └── home_assistant.py           # Home Assistant API
├── telegram_bot/                    # Telegram
│   └── bot.py                      # Telegram bot
├── gui/                            # GUI
│   └── dashboard.py                # PyQt5 dashboard
├── workspace/                       # File workspace
├── faces/                          # Face database
├── chroma_db/                      # Vector database
└── README.md
```

## 🚀 Installation

### Prerequisites

- Python 3.10+
- Ollama installed and running
- Windows 10/11

### Step 1: Install Ollama

Download from: https://ollama.com

### Step 2: Pull Model

```bash
ollama pull llama3
```

### Step 3: Install Dependencies

```bash
cd jarvis_v2
pip install -r requirements.txt
```

### Step 4: Install Playwright Browsers

```bash
playwright install chromium
```

### Step 5: Configure (Optional)

Edit `config.py` to customize:

- Enable/disable features
- Set API tokens (Home Assistant, Telegram)
- Configure paths and thresholds

## 🎯 Usage

### Start JARVIS

```bash
python main.py
```

### Voice Mode

1. Say "Hey Jarvis" to activate
2. Speak your command
3. JARVIS responds and executes

### Text Mode

Type commands in terminal:

```
You: open notepad
You: search Python tutorial
You: remember I like dark mode
```

### GUI Mode

PyQt5 dashboard with:

- Real-time system status
- Conversation log
- Control buttons
- Iron Man dark theme

## 💡 Supported Commands

### Desktop

- "Open notepad/chrome/calculator"
- "Type Hello World"
- "Screenshot"
- "Close notepad"

### Browser

- "Search for Python"
- "Go to youtube.com"
- "YouTube music"

### Files

- "Create file test.txt"
- "Read file test.txt"
- "List folder"

### Memory

- "Remember I like dark mode"
- "Recall my name"
- "Who am I"

### Smart Home

- "Turn on lights"
- "Toggle fan"

### AI Chat

- "How are you?"
- "What is AI?"
- "Explain quantum computing"

## 🔧 Configuration

### Key Settings (config.py)

```python
# AI Brain
OLLAMA_MODEL = "llama3"
OLLAMA_URL = "http://localhost:11434"

# Voice
VOICE_ENABLED = True
WAKE_WORD = "hey jarvis"
TTS_VOICE = "en-US-GuyNeural"

# Vision
CAMERA_ENABLED = True
FACE_RECOGNITION_ON = True
GESTURE_CONTROL_ON = True

# Smart Home
SMART_HOME_ENABLED = False
HA_URL = "http://homeassistant.local:8123"

# Telegram
TELEGRAM_ENABLED = False
TELEGRAM_TOKEN = ""

# GUI
GUI_THEME = "dark"
GUI_BG = "#0a0a0a"
GUI_ACCENT = "#FF4444"
```

## 🔍 Troubleshooting

### Ollama Connection

```bash
ollama serve
```

### Vision Modules

- Install Tesseract for OCR
- Download YOLO model automatically on first use

### Voice Issues

- Check microphone permissions
- Ensure sounddevice is installed
- Verify edge-tts connection

## 📝 Development

### Testing Individual Modules

Each module has a `test()` function:

```bash
python -m voice.tts
python -m brain.ollama_client
python -m vision.camera
```

### Adding New Features

1. Create module in appropriate directory
2. Implement with error handling
3. Add `test()` function
4. Import in main.py
5. Update README

## 🎨 Customization

### GUI Theme

Edit colors in config.py:

- GUI_BG: Background color
- GUI_ACCENT: Accent color (red)
- GUI_GOLD: Gold highlights

### Voice

- TTS_VOICE: Edge TTS voice
- TTS_RATE: Speech speed
- TTS_FALLBACK: Enable pyttsx3 fallback

## Telegram Remote Control

Control JARVIS from your phone via Telegram.

### Setup Instructions

1. **Get Telegram Bot Token:**
   - Open Telegram → search @BotFather
   - Send `/newbot`
   - Choose name: "My JARVIS"
   - Choose username: "myjarvis_bot"
   - Copy the token → paste in `config.py` `TELEGRAM_TOKEN`

2. **Get Your User ID:**
   - Search @userinfobot in Telegram
   - Send `/start`
   - Copy your ID → paste in `config.py` `TELEGRAM_ALLOWED_USERS`

3. **Enable Telegram:**
   - Set `TELEGRAM_ENABLED = True` in `config.py`
   - Restart JARVIS

### Available Commands

- `/start` - Initialize JARVIS
- `/status` - System status report
- `/screenshot` - Take screenshot
- `/camera` - Capture webcam frame
- `/help` - Show all commands
- Any text message - Process as command

### Examples

- "open notepad" - Launch application
- "search Python tutorial" - Web search
- "remember I like dark mode" - Remember info
- "what is AI" - AI chat

### Security

- Add your user ID to `TELEGRAM_ALLOWED_USERS` for security
- Empty list allows all users (dev mode)
- All commands are logged

## 📄 License

Open source for personal and educational use.

## 🙏 Acknowledgments

- Ollama for local LLM
- faster-whisper for STT
- edge-tts for TTS
- OpenCV for vision
- PyQt5 for GUI
- LangGraph for agents

---

**JARVIS AI Assistant - Your Local AI Operating System**
