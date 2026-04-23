"""
Motion Detection Module
OpenCV background subtraction for motion detection
"""

import logging
import threading
from typing import Optional, Callable
import numpy as np

logger = logging.getLogger(__name__)

try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    logger.warning("opencv-python not available")

from config import MOTION_ALERT_ON


# Global state
_motion_thread = None
_callback = None
_running = False


def start_motion_detection(callback: Optional[Callable] = None) -> None:
    """
    Start motion detection in background thread
    
    Args:
        callback (callable): Function to call when motion detected
    """
    global _motion_thread, _callback, _running
    
    if not MOTION_ALERT_ON:
        logger.warning("Motion detection disabled in config")
        return
    
    if not OPENCV_AVAILABLE:
        logger.error("opencv-python not available")
        return
    
    if _running:
        logger.warning("Motion detection already running")
        return
    
    _callback = callback
    _running = True
    
    def _motion_loop():
        """
        Background thread for motion detection
        """
        try:
            # Initialize camera
            cap = cv2.VideoCapture(0)
            
            # Initialize background subtractor
            bg_subtractor = cv2.createBackgroundSubtractorMOG2()
            
            logger.info("Motion detection started")
            
            while _running:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Apply background subtraction
                fg_mask = bg_subtractor.apply(frame)
                
                # Count non-zero pixels (motion)
                motion_pixels = cv2.countNonZero(fg_mask)
                
                # Threshold for motion detection
                if motion_pixels > 5000:  # Adjust threshold as needed
                    logger.info("Motion detected")
                    if _callback:
                        _callback(frame)
                
                import time
                time.sleep(0.1)
            
            cap.release()
            logger.info("Motion detection stopped")
            
        except Exception as e:
            logger.error(f"Error in motion detection: {e}")
            _running = False
    
    _motion_thread = threading.Thread(target=_motion_loop, daemon=True)
    _motion_thread.start()


def test() -> None:
    """
    Test motion detection
    """
    print("Testing motion detection...")
    print("Move in front of camera to trigger detection. Press Ctrl+C to stop...")
    
    def _motion_callback(frame):
        print("MOTION DETECTED!")
        try:
            import winsound
            winsound.Beep(1000, 200)
        except:
            pass
    
    start_motion_detection(_motion_callback)
    
    try:
        import time
        time.sleep(30)  # Run for 30 seconds
    except KeyboardInterrupt:
        pass
    finally:
        global _running
        _running = False
    
    print("Motion detection test complete.")


if __name__ == "__main__":
    test()
