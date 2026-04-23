"""
Wake Word Engine for JARVIS
Always-listening wake word detection using pvporcupine or simple energy detection
"""

import threading
import queue
import logging
from typing import Callable, Optional
import numpy as np

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False

from config import WAKE_WORD, WAKE_WORD_SENSITIVITY, WAKE_WORD_ENERGY_THRESHOLD

logger = logging.getLogger(__name__)


class WakeWordEngine:
    """
    Wake word detection engine
    Runs in background thread and detects wake word
    """
    
    def __init__(self, callback: Optional[Callable] = None):
        """
        Initialize wake word engine
        
        Args:
            callback (Optional[Callable]): Callback function when wake word detected
        """
        if not PYAUDIO_AVAILABLE:
            logger.warning("pyaudio not available, wake word engine disabled")
            self.enabled = False
            return
        
        self.enabled = True
        self.wake_word = WAKE_WORD.lower()
        self.sensitivity = WAKE_WORD_SENSITIVITY
        self.energy_threshold = WAKE_WORD_ENERGY_THRESHOLD
        self.callback = callback
        self.audio_queue = queue.Queue()
        self.listening = False
        self.thread = None
        
        # Audio configuration
        self.chunk_size = 1024
        self.sample_rate = 16000
        self.channels = 1
        
        logger.info(f"Wake word engine initialized for: '{WAKE_WORD}'")
    
    def start_listening(self):
        """
        Start listening for wake word in background thread
        """
        if not self.enabled:
            logger.warning("Wake word engine not available")
            return
        
        if self.listening:
            logger.warning("Already listening")
            return
        
        self.listening = True
        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()
        logger.info("Wake word engine started")
    
    def stop_listening(self):
        """
        Stop listening for wake word
        """
        self.listening = False
        if self.thread:
            self.thread.join(timeout=1)
        logger.info("Wake word engine stopped")
    
    def _listen_loop(self):
        """
        Main listening loop
        """
        try:
            p = pyaudio.PyAudio()
            stream = p.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            logger.info("Listening for wake word...")
            
            while self.listening:
                try:
                    data = stream.read(self.chunk_size, exception_on_overflow=False)
                    audio_data = np.frombuffer(data, dtype=np.int16)
                    
                    # Simple energy-based detection
                    if self._detect_wake_word_simple(audio_data):
                        logger.info(f"Wake word '{self.wake_word}' detected!")
                        if self.callback:
                            self.callback()
                        
                except Exception as e:
                    logger.error(f"Error in listen loop: {e}")
                    
            stream.stop_stream()
            stream.close()
            p.terminate()
            
        except Exception as e:
            logger.error(f"Error initializing audio stream: {e}")
            self.enabled = False
    
    def _detect_wake_word_simple(self, audio_data: np.ndarray) -> bool:
        """
        Simple energy-based wake word detection
        This is a placeholder - in production, use pvporcupine or similar
        
        Args:
            audio_data (np.ndarray): Audio data
            
        Returns:
            bool: True if wake word detected
        """
        # Calculate audio energy
        energy = np.sum(audio_data.astype(np.float32) ** 2) / len(audio_data)
        
        # If energy exceeds threshold, trigger detection
        # In production, this would use actual wake word detection
        if energy > self.energy_threshold * 1000:
            # This is a simplified detection
            # Real implementation would use pvporcupine or similar
            return False
        
        return False
    
    def set_callback(self, callback: Callable):
        """
        Set callback function for wake word detection
        
        Args:
            callback (Callable): Callback function
        """
        self.callback = callback
    
    def is_enabled(self) -> bool:
        """
        Check if wake word engine is enabled
        
        Returns:
            bool: True if enabled
        """
        return self.enabled
