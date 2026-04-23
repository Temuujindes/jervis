"""
Configuration System for JARVIS AI Assistant
Central configuration management for all modules
"""

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent
WORKSPACE_DIR = BASE_DIR / "workspace"
FACES_DIR = BASE_DIR / "faces"
CHROMA_PATH = BASE_DIR / "chroma_db"

# Ensure directories exist
WORKSPACE_DIR.mkdir(exist_ok=True)
FACES_DIR.mkdir(exist_ok=True)
CHROMA_PATH.mkdir(exist_ok=True)

# ── AI Brain ─────────────────────────────────────────────────────────
OLLAMA_MODEL = "llama3"
OLLAMA_URL = "http://localhost:11434/api/chat"
SYSTEM_PROMPT = """
You are JARVIS, an AI assistant like Iron Man's JARVIS.
Personality: calm, intelligent, concise, proactive.
Rules:
- Max 2 sentences per response
- Respond in user's language
- For computer actions use format:
  ACTION:<type>|PARAMS:<value>
  
Action types:
  open_app, web_search, open_url, type_text,
  create_file, read_file, remember, recall,
  screenshot, youtube, smart_home, ai_chat

Always think step by step for complex tasks.
"""

# ── Voice Input ──────────────────────────────────────────────────────
VOICE_ENABLED = True
STT_MODEL = "base"
STT_LANGUAGE = "en"
MIC_SAMPLE_RATE = 16000
MIC_DURATION = 3
SILENCE_THRESHOLD = 0.01
SILENCE_DURATION = 2.0

# ── Voice Output ─────────────────────────────────────────────────────
TTS_VOICE = "en-US-GuyNeural"
TTS_RATE = "+10%"
TTS_FALLBACK = True

# ── Wake Word ────────────────────────────────────────────────────────
WAKE_WORD_ENABLED = False  # Disabled due to disk space (requires openwakeword)
WAKE_WORD = "hey jarvis"
ACTIVATION_SOUND = True

# ── Memory ───────────────────────────────────────────────────────────
DB_PATH = "jarvis_memory.db"
CHROMA_PATH = "./chroma_db"
MAX_HISTORY = 50

# ── Safety ───────────────────────────────────────────────────────────
SAFE_MODE = True
REQUIRE_CONFIRMATION = True
DANGEROUS_ACTIONS = ["delete", "format", "shutdown", "restart"]
ALLOWED_DIRECTORIES = ["./workspace", "./data"]

# ── Apps ─────────────────────────────────────────────────────────────
APPS = {
    "notepad": "notepad.exe",
    "chrome": "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "calculator": "calc.exe",
    "explorer": "explorer.exe",
    "vscode": "code",
    "spotify": "spotify.exe",
    "discord": "C:/Users/Dell/AppData/Local/Discord/app-1.0.9155/Discord.exe",
    "telegram": "telegram.exe",
    "steam": "C:/Program Files (x86)/Steam/steam.exe"
}

# ── File System ──────────────────────────────────────────────────────
WORKSPACE_DIR = "./workspace"

# ── Camera ───────────────────────────────────────────────────────────
CAMERA_ENABLED = True
CAMERA_INDEX = 0
FACE_RECOGNITION_ON = True
EMOTION_DETECTION_ON = True
GESTURE_CONTROL_ON = True
MOTION_ALERT_ON = True
YOLO_MODEL = "yolov8n.pt"

# ── Gesture Map ──────────────────────────────────────────────────────
GESTURES = {
    "stop": "pause_all",
    "thumbs_up": "volume_up",
    "thumbs_down": "volume_down",
    "peace": "screenshot",
    "call": "send_telegram"
}

# ── Smart Home ───────────────────────────────────────────────────────
SMART_HOME_ENABLED = False
HA_URL = "http://homeassistant.local:8123"
HA_TOKEN = ""

# ── Telegram ─────────────────────────────────────────────────────────
TELEGRAM_ENABLED = True
# Get token from @BotFather on Telegram
TELEGRAM_TOKEN = "8606141450:AAEgZwLsIAlUjDQ1rQ-Wx2ODI7I2LFBsg4o"
# Get your user_id from @userinfobot on Telegram
TELEGRAM_ALLOWED_USERS = [8245178159]  # Empty = allow all (dev mode), add user IDs for security

# ── GUI ──────────────────────────────────────────────────────────────
GUI_ENABLED = True
GUI_THEME = "dark"
GUI_BG = "#0a0a0a"
GUI_ACCENT = "#FF4444"
GUI_GOLD = "#FFD700"
GUI_UPDATE_MS = 1000
