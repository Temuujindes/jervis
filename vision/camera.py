"""
Camera Module
OpenCV webcam controller
"""

import logging
from typing import Optional
import numpy as np

logger = logging.getLogger(__name__)

try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    logger.warning("opencv-python not available")

from config import CAMERA_ENABLED, CAMERA_INDEX


# Global camera instance
_camera = None
_running = False


def start_camera() -> bool:
    """
    Start camera
    
    Returns:
        bool: True if successful
    """
    global _camera, _running
    
    if not CAMERA_ENABLED:
        logger.warning("Camera disabled in config")
        return False
    
    if not OPENCV_AVAILABLE:
        logger.error("opencv-python not available")
        return False
    
    if _running:
        logger.warning("Camera already running")
        return True
    
    try:
        _camera = cv2.VideoCapture(CAMERA_INDEX)
        if _camera.isOpened():
            _running = True
            logger.info(f"Camera started (index: {CAMERA_INDEX})")
            return True
        else:
            logger.error("Failed to open camera")
            return False
    except Exception as e:
        logger.error(f"Error starting camera: {e}")
        return False


def get_frame() -> Optional[np.ndarray]:
    """
    Get frame from camera
    
    Returns:
        np.ndarray or None: Camera frame
    """
    global _camera
    
    if not _running or _camera is None:
        logger.warning("Camera not running")
        return None
    
    try:
        ret, frame = _camera.read()
        if ret:
            return frame
        else:
            logger.error("Failed to read frame")
            return None
    except Exception as e:
        logger.error(f"Error getting frame: {e}")
        return None


def stop_camera() -> None:
    """
    Stop camera
    """
    global _camera, _running
    
    if _camera:
        _camera.release()
        _camera = None
        _running = False
        logger.info("Camera stopped")


def test() -> None:
    """
    Test camera
    """
    print("Testing camera...")
    
    if not start_camera():
        print("Failed to start camera")
        return
    
    print("Camera started. Press 'q' to quit...")
    
    try:
        while True:
            frame = get_frame()
            if frame is not None:
                cv2.imshow('Camera Test', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        stop_camera()
        cv2.destroyAllWindows()
    
    print("Camera test complete.")


if __name__ == "__main__":
    test()
