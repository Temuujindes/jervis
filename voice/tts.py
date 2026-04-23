"""
Text-to-Speech Module
edge-tts primary with pyttsx3 fallback
"""

import asyncio
import threading
import os
import sys
import platform
from typing import Optional
import logging

logger = logging.getLogger(__name__)

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    logger.warning("edge-tts not available, will use fallback")

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False
    logger.warning("pyttsx3 not available")

from config import TTS_VOICE, TTS_RATE, TTS_FALLBACK


def _play_audio_file(file_path: str) -> None:
    """
    Play audio file using system default player
    
    Args:
        file_path (str): Path to audio file
    """
    try:
        if platform.system() == "Windows":
            os.startfile(file_path)
        elif platform.system() == "Darwin":  # macOS
            os.system(f"open '{file_path}'")
        else:  # Linux
            os.system(f"xdg-open '{file_path}'")
    except Exception as e:
        logger.error(f"Error playing audio file: {e}")


async def _speak_edge_tts(text: str) -> None:
    """
    Speak using edge-tts (async)
    
    Args:
        text (str): Text to speak
    """
    if not EDGE_TTS_AVAILABLE:
        raise ImportError("edge-tts not available")
    
    try:
        communicate = edge_tts.Communicate(text, TTS_VOICE)
        temp_file = "temp_audio.mp3"
        await communicate.save(temp_file)
        
        # Play audio using system default player
        _play_audio_file(temp_file)
        
        # Wait for audio to play (estimate based on text length)
        # ~0.1 seconds per character plus buffer
        wait_time = max(2, len(text) * 0.1)
        await asyncio.sleep(wait_time)
        
        # Clean up temp file
        try:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except:
            pass
    except Exception as e:
        logger.error(f"Error with edge-tts: {e}")
        raise


def _speak_pyttsx3(text: str) -> None:
    """
    Speak using pyttsx3 (blocking)
    
    Args:
        text (str): Text to speak
    """
    if not PYTTSX3_AVAILABLE:
        raise ImportError("pyttsx3 not available")
    
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', TTS_RATE)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        logger.error(f"Error with pyttsx3: {e}")
        raise


def speak(text: str) -> None:
    """
    Speak the given text (non-blocking)
    
    Args:
        text (str): Text to speak
    """
    if not text:
        return
    
    logger.info(f"Speaking: {text[:50]}...")
    
    def _speak_thread():
        try:
            if EDGE_TTS_AVAILABLE:
                # Run async edge-tts in thread
                logger.info("Using edge-tts")
                asyncio.run(_speak_edge_tts(text))
            elif PYTTSX3_AVAILABLE and TTS_FALLBACK:
                logger.info("Using pyttsx3 fallback")
                _speak_pyttsx3(text)
            else:
                logger.warning("No TTS engine available")
        except Exception as e:
            logger.error(f"Error speaking with primary: {e}")
            # Try fallback
            if PYTTSX3_AVAILABLE and TTS_FALLBACK:
                try:
                    _speak_pyttsx3(text)
                except Exception as e2:
                    logger.error(f"Fallback TTS also failed: {e2}")
    
    thread = threading.Thread(target=_speak_thread, daemon=True)
    thread.start()


def beep() -> None:
    """
    Play activation beep sound
    """
    try:
        if platform.system() == "Windows":
            import winsound
            winsound.Beep(1000, 200)  # 1000Hz for 200ms
        else:
            # For non-Windows, use system bell
            print('\a', end='', flush=True)
    except ImportError:
        logger.warning("winsound not available (Windows only)")
        print('\a', end='', flush=True)
    except Exception as e:
        logger.error(f"Error playing beep: {e}")


def test() -> None:
    """
    Test TTS by speaking a sample message
    """
    print("Testing TTS...")
    print("Playing beep...")
    beep()
    print("Speaking test message...")
    speak("JARVIS online. All systems ready.")
    print("TTS test complete.")


if __name__ == "__main__":
    test()
