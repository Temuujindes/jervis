"""
Speech-to-Text Module
sounddevice + faster-whisper (NO pyaudio)
"""

import numpy as np
import logging
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import sounddevice as sd
    SOUNDDEVICE_AVAILABLE = True
except ImportError:
    SOUNDDEVICE_AVAILABLE = False
    logger.warning("sounddevice not available")

try:
    from faster_whisper import WhisperModel
    FASTER_WHISPER_AVAILABLE = True
except ImportError:
    FASTER_WHISPER_AVAILABLE = False
    logger.warning("faster-whisper not available")

from config import STT_MODEL, STT_LANGUAGE, MIC_SAMPLE_RATE, MIC_DURATION, SILENCE_THRESHOLD, SILENCE_DURATION, VOICE_ENABLED


# Initialize Whisper model lazily
_whisper_model = None


def _get_whisper_model():
    """
    Get or initialize Whisper model
    
    Returns:
        WhisperModel or None
    """
    global _whisper_model
    if _whisper_model is None and FASTER_WHISPER_AVAILABLE:
        try:
            _whisper_model = WhisperModel(STT_MODEL, device="cpu", compute_type="int8")
            logger.info(f"Whisper model loaded: {STT_MODEL}")
        except Exception as e:
            logger.error(f"Error loading Whisper model: {e}")
    return _whisper_model


def record_audio(duration: int = MIC_DURATION, sample_rate: int = MIC_SAMPLE_RATE) -> Optional[np.ndarray]:
    """
    Record audio from microphone
    
    Args:
        duration (int): Recording duration in seconds
        sample_rate (int): Sample rate in Hz
        
    Returns:
        np.ndarray or None: Audio data
    """
    if not SOUNDDEVICE_AVAILABLE:
        logger.error("sounddevice not available")
        return None
    
    try:
        logger.info(f"Recording for {duration} seconds... (speak now)")
        audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
        sd.wait()  # Wait until recording is finished
        logger.info("Recording complete")
        return audio
    except Exception as e:
        logger.error(f"Error recording audio: {e}")
        return None


def transcribe(audio: np.ndarray, language: str = STT_LANGUAGE, partial_callback=None) -> Optional[str]:
    """
    Transcribe audio to text using faster-whisper
    
    Args:
        audio (np.ndarray): Audio data
        language (str): Language code
        partial_callback (callable): Callback for partial results (optional)
        
    Returns:
        str or None: Transcribed text
    """
    if not FASTER_WHISPER_AVAILABLE:
        logger.error("faster-whisper not available")
        return None
    
    model = _get_whisper_model()
    if model is None:
        return None
    
    try:
        # Flatten audio if needed
        if len(audio.shape) > 1:
            audio = audio.flatten()
        
        # Transcribe with streaming
        segments, info = model.transcribe(audio, language=language)
        
        # Process segments with live callback
        full_text = ""
        for segment in segments:
            segment_text = segment.text.strip()
            if segment_text:
                full_text += " " + segment_text
                # Call partial callback if provided
                if partial_callback:
                    partial_callback(full_text.strip())
        
        logger.info(f"Transcribed: {full_text.strip()}")
        return full_text.strip()
    except Exception as e:
        logger.error(f"Error transcribing audio: {e}")
        return None


def listen(partial_callback=None) -> Optional[str]:
    """
    Record and transcribe audio in one call
    
    Args:
        partial_callback (callable): Callback for partial results (optional)
        
    Returns:
        str or None: Transcribed text
    """
    if not VOICE_ENABLED:
        logger.warning("Voice input disabled")
        return None
    
    audio = record_audio()
    if audio is None:
        return None
    
    return transcribe(audio, partial_callback=partial_callback)


def test() -> None:
    """
    Test STT by recording 5 seconds and printing transcript
    """
    print("Testing STT...")
    print("Speak now (5 seconds)...")
    
    audio = record_audio(duration=5)
    if audio is not None:
        text = transcribe(audio)
        if text:
            print(f"Transcribed: {text}")
        else:
            print("Transcription failed")
    else:
        print("Recording failed")
    
    print("STT test complete.")


if __name__ == "__main__":
    test()
