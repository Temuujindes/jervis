"""
Voice Output for JARVIS
Converts text to speech using pyttsx3
"""

import logging
import threading
from typing import Optional

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

from config import TTS_ENGINE, TTS_RATE, TTS_VOLUME, TTS_VOICE_ENABLED

logger = logging.getLogger(__name__)


class VoiceOutput:
    """
    Text-to-speech engine for JARVIS
    """
    
    def __init__(self):
        """
        Initialize voice output
        """
        self.enabled = TTS_VOICE_ENABLED
        self.engine = None
        self.speaking = False
        self.lock = threading.Lock()
        
        if not PYTTSX3_AVAILABLE:
            logger.warning("pyttsx3 not available, voice output disabled")
            self.enabled = False
            return
        
        self._initialize_engine()
        logger.info(f"Voice output initialized (enabled: {self.enabled})")
    
    def _initialize_engine(self):
        """
        Initialize TTS engine
        """
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', TTS_RATE)
            self.engine.setProperty('volume', TTS_VOLUME)
            
            # Try to set a natural voice
            voices = self.engine.getProperty('voices')
            if voices:
                # Prefer English voice
                for voice in voices:
                    if 'english' in voice.name.lower() or 'en' in voice.id.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
            
            logger.info("TTS engine initialized")
        except Exception as e:
            logger.error(f"Error initializing TTS engine: {e}")
            self.enabled = False
    
    def speak(self, text: str, block: bool = True) -> bool:
        """
        Speak the given text
        
        Args:
            text (str): Text to speak
            block (bool): Whether to block until speaking completes
            
        Returns:
            bool: True if successful
        """
        if not self.enabled or not self.engine:
            logger.debug("Voice output disabled or engine not available")
            return False
        
        try:
            with self.lock:
                # Clean text for speech
                clean_text = self._clean_text(text)
                
                if not clean_text:
                    return False
                
                logger.info(f"Speaking: {clean_text[:100]}...")
                
                if block:
                    self.engine.say(clean_text)
                    self.engine.runAndWait()
                else:
                    # Non-blocking speak in thread with retry
                    def speak_thread():
                        max_retries = 2
                        for attempt in range(max_retries):
                            try:
                                self.engine.say(clean_text)
                                self.engine.runAndWait()
                                logger.debug(f"Speak thread completed successfully (attempt {attempt + 1})")
                                return
                            except Exception as e:
                                logger.error(f"Error in speak thread (attempt {attempt + 1}/{max_retries}): {e}")
                                if attempt == max_retries - 1:
                                    logger.error(f"Failed to speak after {max_retries} attempts")
                    
                    thread = threading.Thread(target=speak_thread, daemon=True)
                    thread.start()
                    logger.debug(f"Speak thread started for: {clean_text[:50]}...")
                
                return True
                
        except Exception as e:
            logger.error(f"Error speaking: {e}")
            return False
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text for speech - remove markdown and special symbols
        
        Args:
            text (str): Original text
            
        Returns:
            str: Cleaned text
        """
        # Remove markdown symbols
        text = text.replace('**', '')
        text = text.replace('*', '')
        text = text.replace('#', '')
        text = text.replace('`', '')
        text = text.replace('_', '')
        text = text.replace('-', ' ')
        
        # Remove formatting keywords
        text = text.replace('PLAN:', '')
        text = text.replace('EXECUTING:', '')
        text = text.replace('RESULT:', '')
        text = text.replace('Status:', '')
        
        return text.strip()
    
    def stop(self):
        """
        Stop current speech
        """
        if self.engine:
            try:
                self.engine.stop()
            except Exception as e:
                logger.error(f"Error stopping speech: {e}")
    
    def is_speaking(self) -> bool:
        """
        Check if currently speaking
        
        Returns:
            bool: True if speaking
        """
        return self.speaking
    
    def set_rate(self, rate: int):
        """
        Set speech rate
        
        Args:
            rate (int): Speech rate
        """
        if self.engine:
            self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """
        Set speech volume
        
        Args:
            volume (float): Volume (0.0 to 1.0)
        """
        if self.engine:
            self.engine.setProperty('volume', volume)
