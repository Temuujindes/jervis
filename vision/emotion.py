"""
Emotion Detection Module
DeepFace for mood detection
"""

import logging
from typing import Optional
import numpy as np

logger = logging.getLogger(__name__)

try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False
    logger.warning("deepface not available")

from config import EMOTION_DETECTION_ON


def detect_emotion(frame: np.ndarray) -> str:
    """
    Detect emotion in frame
    
    Args:
        frame (np.ndarray): Camera frame
        
    Returns:
        str: Detected emotion
    """
    if not DEEPFACE_AVAILABLE or not EMOTION_DETECTION_ON:
        return "Unknown"
    
    try:
        result = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)
        
        if result and len(result) > 0:
            emotions = result[0]['emotion']
            dominant_emotion = max(emotions, key=emotions.get)
            logger.debug(f"Detected emotion: {dominant_emotion}")
            return dominant_emotion
        
        return "Unknown"
    except Exception as e:
        logger.error(f"Error detecting emotion: {e}")
        return "Unknown"


def test() -> None:
    """
    Test emotion detection
    """
    print("Testing emotion detection...")
    
    if not DEEPFACE_AVAILABLE:
        print("DeepFace not available, skipping test")
        return
    
    from .camera import start_camera, get_frame, stop_camera
    
    if not start_camera():
        print("Failed to start camera")
        return
    
    print("Camera started. Press 'q' to quit...")
    
    try:
        import cv2
        while True:
            frame = get_frame()
            if frame is not None:
                emotion = detect_emotion(frame)
                
                # Display result
                cv2.putText(frame, f"Emotion: {emotion}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.imshow('Emotion Detection Test', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        stop_camera()
        cv2.destroyAllWindows()
    
    print("Emotion detection test complete.")


if __name__ == "__main__":
    test()
