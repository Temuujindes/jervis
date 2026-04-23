"""
Speech-to-Text for JARVIS
Convert voice input to text using Whisper
"""

import logging
import tempfile
import os
from typing import Optional

try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

from config import WHISPER_MODEL, WHISPER_DEVICE, STT_LANGUAGE

logger = logging.getLogger(__name__)


class SpeechToText:
    """
    Speech-to-Text converter using Whisper
    """
    
    def __init__(self):
        """
        Initialize speech-to-text engine
        """
        self.model_name = WHISPER_MODEL
        self.device = WHISPER_DEVICE
        self.language = STT_LANGUAGE
        self.model = None
        
        if WHISPER_AVAILABLE:
            try:
                self._load_model()
            except Exception as e:
                logger.error(f"Failed to load Whisper model: {e}")
                self.model = None
        else:
            logger.warning("Whisper not available, speech-to-text disabled")
    
    def _load_model(self):
        """
        Load Whisper model
        """
        try:
            logger.info(f"Loading Whisper model: {self.model_name}")
            self.model = whisper.load_model(self.model_name, device=self.device)
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading Whisper model: {e}")
            raise
    
    def transcribe(self, audio_file_path: str) -> Optional[str]:
        """
        Transcribe audio file to text
        
        Args:
            audio_file_path (str): Path to audio file
            
        Returns:
            Optional[str]: Transcribed text
        """
        if not self.model:
            logger.error("Whisper model not loaded")
            return None
        
        try:
            logger.info(f"Transcribing audio file: {audio_file_path}")
            result = self.model.transcribe(
                audio_file_path,
                language=self.language,
                fp16=False
            )
            text = result["text"].strip()
            logger.info(f"Transcription: {text}")
            return text
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            return None
    
    def transcribe_from_microphone(self, duration: int = 5) -> Optional[str]:
        """
        Record from microphone and transcribe
        
        Args:
            duration (int): Recording duration in seconds
            
        Returns:
            Optional[str]: Transcribed text
        """
        if not SPEECH_RECOGNITION_AVAILABLE:
            logger.error("SpeechRecognition not available")
            return None
        
        try:
            recognizer = sr.Recognizer()
            
            with sr.Microphone() as source:
                logger.info(f"Listening for {duration} seconds...")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=duration + 2, phrase_time_limit=duration)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_path = temp_file.name
                with open(temp_path, "wb") as f:
                    f.write(audio.get_wav_data())
            
            # Transcribe
            text = self.transcribe(temp_path)
            
            # Clean up
            os.unlink(temp_path)
            
            return text
            
        except sr.WaitTimeoutError:
            logger.warning("No speech detected")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error recording from microphone: {e}")
            return None
    
    def transcribe_google(self, audio_file_path: str) -> Optional[str]:
        """
        Fallback: Use Google Speech Recognition
        
        Args:
            audio_file_path (str): Path to audio file
            
        Returns:
            Optional[str]: Transcribed text
        """
        if not SPEECH_RECOGNITION_AVAILABLE:
            logger.error("SpeechRecognition not available")
            return None
        
        try:
            recognizer = sr.Recognizer()
            
            with sr.AudioFile(audio_file_path) as source:
                audio = recognizer.record(source)
            
            text = recognizer.recognize_google(audio)
            logger.info(f"Google transcription: {text}")
            return text
            
        except sr.UnknownValueError:
            logger.warning("Google Speech Recognition could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Google Speech Recognition error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error with Google transcription: {e}")
            return None
