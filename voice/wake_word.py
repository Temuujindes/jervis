"""
Wake Word Detection Module
openwakeword "hey jarvis" detection (NO pyaudio)
"""

import threading
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)

try:
    import openwakeword
    import sounddevice as sd
    OPENWAKEWORD_AVAILABLE = True
except ImportError:
    OPENWAKEWORD_AVAILABLE = False
    logger.warning("openwakeword or sounddevice not available")

from config import WAKE_WORD, WAKE_WORD_ENABLED, MIC_SAMPLE_RATE, ACTIVATION_SOUND


# Global state
_listening_thread = None
_callback = None
_running = False


def _wake_word_callback(keyword: str):
    """
    Internal callback when wake word detected
    
    Args:
        keyword (str): Detected keyword
    """
    global _callback
    logger.info(f"Wake word detected: {keyword}")
    
    if _callback:
        _callback(keyword)


def start_listening(callback: Optional[Callable] = None) -> None:
    """
    Start wake word detection in background thread
    
    Args:
        callback (callable): Function to call when wake word detected
    """
    global _listening_thread, _callback, _running
    
    if not WAKE_WORD_ENABLED:
        logger.warning("Wake word detection disabled in config")
        return
    
    if not OPENWAKEWORD_AVAILABLE:
        logger.error("openwakeword not available")
        return
    
    if _running:
        logger.warning("Wake word detection already running")
        return
    
    _callback = callback
    _running = True
    
    def _listen_loop():
        """
        Background thread for wake word detection
        """
        try:
            # Initialize openwakeword model
            oww = openwakeword.Model()
            
            logger.info(f"Listening for wake word: {WAKE_WORD}")
            
            # Audio callback
            def _audio_callback(indata, frames, time, status):
                if status:
                    logger.warning(f"Audio callback status: {status}")
                
                # Predict wake word
                prediction = oww.predict(indata)
                
                # Check if wake word detected
                if prediction.get(WAKE_WORD, 0) > 0.5:
                    _wake_word_callback(WAKE_WORD)
            
            # Start audio stream
            with sd.InputStream(callback=_audio_callback, 
                               channels=1, 
                               samplerate=MIC_SAMPLE_RATE,
                               blocksize=512):
                while _running:
                    import time
                    time.sleep(0.1)
                    
        except Exception as e:
            logger.error(f"Error in wake word detection: {e}")
            _running = False
    
    _listening_thread = threading.Thread(target=_listen_loop, daemon=True)
    _listening_thread.start()
    logger.info("Wake word detection started")


def stop_listening() -> None:
    """
    Stop wake word detection
    """
    global _running, _listening_thread
    
    _running = False
    
    if _listening_thread:
        _listening_thread.join(timeout=2)
        _listening_thread = None
    
    logger.info("Wake word detection stopped")


def test() -> None:
    """
    Test wake word detection (prints "DETECTED" when triggered)
    """
    print("Testing wake word detection...")
    print(f"Say '{WAKE_WORD}' to trigger...")
    
    def _test_callback(keyword: str):
        print(f"DETECTED: {keyword}")
        if ACTIVATION_SOUND:
            try:
                import winsound
                winsound.Beep(1000, 200)
            except:
                pass
    
    start_listening(_test_callback)
    
    try:
        import time
        time.sleep(30)  # Listen for 30 seconds
    except KeyboardInterrupt:
        pass
    finally:
        stop_listening()
    
    print("Wake word test complete.")


if __name__ == "__main__":
    test()
