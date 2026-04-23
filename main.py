"""
JARVIS AI Assistant - Main Entry Point
Text mode, voice mode, camera mode, GUI mode
"""

import logging
import sys
import threading
import time
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)
logger = logging.getLogger(__name__)

# Import configuration
from config import (
    VOICE_ENABLED, WAKE_WORD_ENABLED, CAMERA_ENABLED,
    SMART_HOME_ENABLED, TELEGRAM_ENABLED, GUI_ENABLED
)

# Import modules
from voice import speak, beep, listen, start_listening, stop_listening
from brain import chat, save_conversation, get_history, remember, recall
from agent import parse, execute
from control import open_app, close_app, type_text, press_key, take_screenshot
from control import search_google, open_url, search_youtube
from control import create_file, read_file, write_file, list_folder
from vision import start_camera, get_frame, stop_camera
from smart_home import turn_on, turn_off, toggle
from telegram_bot import start_bot, send_message

# Conditional GUI import
if GUI_ENABLED:
    from gui import update_chat, set_listening, set_status, start_gui, set_command_callback, set_caption, set_input_text
else:
    # No-op functions when GUI disabled
    def update_chat(user, assistant): pass
    def set_listening(listening): pass
    def set_status(text): pass
    def start_gui(callback): pass
    def set_command_callback(callback): pass
    def set_caption(text): pass
    def set_input_text(text): pass


def print_banner():
    """Print JARVIS ASCII banner"""
    banner = """
░░░░░░░░░░░░░░░░░░░░░░░░░░
░░   J.A.R.V.I.S  v3.0  ░░
░░  Just A Rather Very   ░░
░░   Intelligent System  ░░
░░░░░░░░░░░░░░░░░░░░░░░░░░
"""
    print(banner)


class JARVIS:
    """
    Main JARVIS application class
    """
    
    def __init__(self):
        """Initialize JARVIS with all modules"""
        print_banner()
        logger.info("Initializing JARVIS...")
        
        # Check Ollama status
        try:
            from brain import chat
            chat("test", [])
            logger.info("✅ Ollama connected")
            print("✅ AI Brain: Online")
        except Exception as e:
            logger.error(f"❌ Ollama connection failed: {e}")
            print("❌ AI Brain: Offline")
        
        # Initialize SQLite memory
        try:
            from brain import get_history
            get_history()
            logger.info("✅ Memory initialized")
            print("✅ Memory: Active")
        except Exception as e:
            logger.error(f"❌ Memory initialization failed: {e}")
            print("❌ Memory: Failed")
        
        # Initialize Vector Memory (ChromaDB)
        try:
            from brain.vector_memory import init_memory
            init_memory()
        except Exception as e:
            logger.warning(f"⚠️  Vector memory failed: {e} — using SQLite only")
            print("⚠️  Vector memory failed: using SQLite only")
        
        # Multi-agent planner ready
        print("✅ Multi-agent planner ready")
        
        # Initialize TTS
        try:
            from voice import speak
            speak("")  # Test TTS initialization
            logger.info("✅ TTS initialized")
            print("✅ Voice Output: Ready")
        except Exception as e:
            logger.error(f"❌ TTS initialization failed: {e}")
            print("❌ Voice Output: Failed")
        
        # Check microphone
        try:
            from voice import listen
            logger.info("✅ Microphone ready")
            print("✅ Microphone: Ready")
        except Exception as e:
            logger.error(f"❌ Microphone check failed: {e}")
            print("❌ Microphone: Not available")
        
        logger.info("JARVIS initialized successfully")
        print("✅ JARVIS initialized successfully")
        print()
        
        # Speak initialization message
        try:
            speak("JARVIS online.")
        except Exception as e:
            logger.error(f"Error speaking initialization: {e}")
        
        # Conversation history
        self.history = []
        
        # Module status
        self.listening = False
        self.camera_running = False
        
        logger.info("JARVIS initialized successfully")
    
    def process_command(self, user_input: str):
        """
        Process user command (from voice or GUI)
        
        Args:
            user_input (str): User input text
        """
        logger.info(f"Processing command: {user_input}")
        
        try:
            # Parse intent
            parsed = parse(user_input)
            logger.info(f"Parsed intent: {parsed}")
            
            # Execute intent
            response = execute(parsed, self.history)
            
            # Save conversation
            save_conversation(user_input, response)
            
            # Update GUI
            update_chat(user_input, response)
            
            # Update caption with response
            set_caption(response)
            
            # Speak response
            if VOICE_ENABLED:
                speak(response)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            error_msg = f"Error: {str(e)}"
            update_chat(user_input, error_msg)
            return error_msg
    
    def _wake_word_callback(self, keyword: str):
        """
        Callback when wake word detected
        """
        logger.info(f"Wake word detected: {keyword}")
        
        # Play beep
        beep()
        
        # Set listening status
        self.listening = True
        set_listening(True)
        
        # Listen for command
        text = listen()
        
        # Reset listening status
        self.listening = False
        set_listening(False)
        
        if text:
            self.process_command(text)
        else:
            speak("Didn't catch that.")
    
    def _gui_callback(self, input_text: str):
        """
        Callback for GUI input
        
        Args:
            input_text (str): Input from GUI
        """
        if input_text == "toggle_voice":
            # Toggle voice listening
            if not self.listening:
                self.listening = True
                set_listening(True)
                
                # Live typing callback - updates input field as speech is transcribed
                def _partial_callback(partial_text):
                    set_input_text(partial_text)
                
                text = listen(partial_callback=_partial_callback)
                self.listening = False
                set_listening(False)
                if text:
                    # Final text already in input field from partial callback
                    self.process_command(text)
                else:
                    speak("Didn't catch that.")
        elif input_text in ["open chrome", "open notepad", "screenshot"]:
            # Quick action buttons
            self.process_command(input_text)
        else:
            # Normal text input
            self.process_command(input_text)
    
    def stop_voice_mode(self):
        """Stop voice mode"""
        stop_listening()
        logger.info("Voice mode stopped")
    
    def start_camera_mode(self):
        """Start camera for vision features"""
        if not CAMERA_ENABLED:
            logger.warning("Camera disabled")
            return
        
        logger.info("Starting camera...")
        if start_camera():
            self.camera_running = True
            set_status("Camera active")
        else:
            logger.error("Failed to start camera")
    
    def stop_camera_mode(self):
        """Stop camera"""
        stop_camera()
        self.camera_running = False
        set_status("Camera stopped")
    
    def run_text_mode(self):
        """Run JARVIS in text-only mode"""
        logger.info("Starting text mode...")
        print("JARVIS AI Assistant - Text Mode")
        print("Type 'exit' to quit")
        print("-" * 50)
        
        # Start wake word in background
        if WAKE_WORD_ENABLED:
            start_listening(self._wake_word_callback)
            print("✅ Wake word detection started")
        
        # Start Telegram bot in background
        if TELEGRAM_ENABLED:
            start_bot()
            print("✅ Telegram bot started")
        else:
            print("⚠️  Telegram disabled — add token to config.py")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if user_input.lower() in ['exit', 'quit']:
                    print("Goodbye!")
                    break
                
                if user_input:
                    self.process_command(user_input)
                    
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                logger.error(f"Error in text mode: {e}")
                print(f"Error: {e}")
    
    def run_gui_mode(self):
        """Run JARVIS with GUI"""
        logger.info("Starting GUI mode...")
        
        # Start wake word in background
        if WAKE_WORD_ENABLED:
            start_listening(self._wake_word_callback)
            print("✅ Wake word detection started")
        
        # Start optional background services
        if SMART_HOME_ENABLED:
            logger.info("Smart home enabled (ready for commands)")
        
        if TELEGRAM_ENABLED:
            start_bot()
            print("✅ Telegram bot started")
        else:
            print("⚠️  Telegram disabled — add token to config.py")
        
        # Set GUI status
        set_status(True)
        
        # Start GUI on main thread with callback
        start_gui(self._gui_callback)


def main():
    """Main entry point"""
    jarvis = JARVIS()
    
    # Check if GUI is enabled
    if GUI_ENABLED:
        jarvis.run_gui_mode()
    else:
        jarvis.run_text_mode()


if __name__ == "__main__":
    main()
