"""
Object Detection Module
YOLOv8 for detecting objects in frame
"""

import logging
from typing import List
import numpy as np

logger = logging.getLogger(__name__)

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    logger.warning("ultralytics not available")

from config import YOLO_MODEL


# Global YOLO model
_yolo_model = None


def _get_model():
    """
    Get or initialize YOLO model
    
    Returns:
        YOLO model or None
    """
    global _yolo_model
    if _yolo_model is None and YOLO_AVAILABLE:
        try:
            _yolo_model = YOLO(YOLO_MODEL)
            logger.info(f"YOLO model loaded: {YOLO_MODEL}")
        except Exception as e:
            logger.error(f"Error loading YOLO model: {e}")
    return _yolo_model


def detect_objects(frame: np.ndarray) -> List[str]:
    """
    Detect objects in frame
    
    Args:
        frame (np.ndarray): Camera frame
        
    Returns:
        list: Detected object names
    """
    if not YOLO_AVAILABLE:
        logger.warning("YOLO not available")
        return []
    
    model = _get_model()
    if model is None:
        return []
    
    try:
        results = model(frame)
        objects = []
        
        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                class_name = model.names[class_id]
                objects.append(class_name)
        
        logger.debug(f"Detected objects: {objects}")
        return list(set(objects))  # Remove duplicates
    except Exception as e:
        logger.error(f"Error detecting objects: {e}")
        return []


def test() -> None:
    """
    Test object detection
    """
    print("Testing object detection...")
    
    if not YOLO_AVAILABLE:
        print("YOLO not available, skipping test")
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
                objects = detect_objects(frame)
                
                # Display result
                text = f"Objects: {', '.join(objects[:5])}"
                cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.imshow('Object Detection Test', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        stop_camera()
        cv2.destroyAllWindows()
    
    print("Object detection test complete.")


if __name__ == "__main__":
    test()
