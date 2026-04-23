"""
Gesture Detection Module
MediaPipe Hands for hand gesture recognition
"""

import logging
from typing import Optional
import numpy as np

logger = logging.getLogger(__name__)

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logger.warning("mediapipe not available")

from config import GESTURES, GESTURE_CONTROL_ON


# Global MediaPipe hands instance
_hands = None
_mp_hands = None
_mp_drawing = None


def _init_mediapipe():
    """
    Initialize MediaPipe Hands
    """
    global _hands, _mp_hands, _mp_drawing
    if _hands is None and MEDIAPIPE_AVAILABLE:
        try:
            _mp_hands = mp.solutions.hands
            _mp_drawing = mp.solutions.drawing_utils
            _hands = _mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.7
            )
            logger.info("MediaPipe Hands initialized")
        except Exception as e:
            logger.error(f"Error initializing MediaPipe: {e}")


def detect_gesture(frame: np.ndarray) -> str:
    """
    Detect hand gesture in frame
    
    Args:
        frame (np.ndarray): Camera frame
        
    Returns:
        str: Detected gesture or None
    """
    if not MEDIAPIPE_AVAILABLE or not GESTURE_CONTROL_ON:
        return None
    
    _init_mediapipe()
    if _hands is None:
        return None
    
    try:
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) if 'cv2' in globals() else frame
        
        # Process frame
        results = _hands.process(rgb_frame)
        
        if not results.multi_hand_landmarks:
            return None
        
        # Get landmarks
        hand_landmarks = results.multi_hand_landmarks[0]
        
        # Simple gesture detection based on finger positions
        # This is a simplified implementation
        landmarks = hand_landmarks.landmark
        
        # Check for thumbs up (thumb tip above thumb IP)
        if landmarks[4].y < landmarks[3].y and landmarks[8].y > landmarks[6].y:
            return "thumbs_up"
        
        # Check for thumbs down
        elif landmarks[4].y > landmarks[3].y and landmarks[8].y > landmarks[6].y:
            return "thumbs_down"
        
        # Check for peace sign (index and middle up, others down)
        elif landmarks[8].y < landmarks[6].y and landmarks[12].y < landmarks[10].y and landmarks[16].y > landmarks[14].y:
            return "peace"
        
        # Check for stop/open palm (all fingers up)
        elif all(landmarks[i].y < landmarks[i-2].y for i in [8, 12, 16, 20]):
            return "stop"
        
        # Check for call gesture (thumb and pinky up)
        elif landmarks[4].y < landmarks[3].y and landmarks[20].y < landmarks[18].y:
            return "call"
        
        return None
    except Exception as e:
        logger.error(f"Error detecting gesture: {e}")
        return None


def test() -> None:
    """
    Test gesture detection
    """
    print("Testing gesture detection...")
    
    if not MEDIAPIPE_AVAILABLE:
        print("MediaPipe not available, skipping test")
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
                gesture = detect_gesture(frame)
                
                # Display result
                if gesture:
                    action = GESTURES.get(gesture, "Unknown")
                    text = f"Gesture: {gesture} -> {action}"
                    cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                else:
                    cv2.putText(frame, "No gesture", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                cv2.imshow('Gesture Detection Test', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        stop_camera()
        cv2.destroyAllWindows()
    
    print("Gesture detection test complete.")


if __name__ == "__main__":
    test()
