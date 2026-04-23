"""
Face Recognition Module
face-recognition library for identifying people
"""

import logging
from typing import Optional
import numpy as np
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False
    logger.warning("face-recognition not available")

from config import FACES_DIR, FACE_RECOGNITION_ON


# Known faces cache
_known_faces = {}
_known_encodings = []


def _load_known_faces():
    """
    Load known faces from faces directory
    """
    global _known_faces, _known_encodings
    
    if not FACE_RECOGNITION_AVAILABLE:
        return
    
    faces_path = Path(FACES_DIR)
    if not faces_path.exists():
        logger.warning(f"Faces directory not found: {FACES_DIR}")
        return
    
    _known_faces = {}
    _known_encodings = []
    
    for image_file in faces_path.glob("*.jpg"):
        try:
            name = image_file.stem
            image = face_recognition.load_image_file(str(image_file))
            encodings = face_recognition.face_encodings(image)
            
            if encodings:
                _known_faces[name] = encodings[0]
                _known_encodings.append(encodings[0])
                logger.info(f"Loaded face: {name}")
        except Exception as e:
            logger.error(f"Error loading face {image_file}: {e}")


# Load faces on import
_load_known_faces()


def recognize_face(frame: np.ndarray) -> str:
    """
    Recognize face in frame
    
    Args:
        frame (np.ndarray): Camera frame
        
    Returns:
        str: Name or "Unknown"
    """
    if not FACE_RECOGNITION_AVAILABLE or not FACE_RECOGNITION_ON:
        return "Unknown"
    
    try:
        # Detect faces
        face_locations = face_recognition.face_locations(frame)
        face_encodings = face_recognition.face_encodings(frame, face_locations)
        
        if not face_encodings:
            return "Unknown"
        
        # Compare with known faces
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(_known_encodings, face_encoding)
            
            if True in matches:
                match_index = matches.index(True)
                name = list(_known_faces.keys())[match_index]
                return name
        
        return "Unknown"
    except Exception as e:
        logger.error(f"Error recognizing face: {e}")
        return "Unknown"


def add_face(name: str, image_path: str) -> None:
    """
    Add a new face to known faces
    
    Args:
        name (str): Person's name
        image_path (str): Path to image file
    """
    if not FACE_RECOGNITION_AVAILABLE:
        logger.error("face-recognition not available")
        return
    
    try:
        # Copy image to faces directory
        from shutil import copy
        dest = Path(FACES_DIR) / f"{name}.jpg"
        copy(image_path, dest)
        
        # Reload faces
        _load_known_faces()
        
        logger.info(f"Added face: {name}")
    except Exception as e:
        logger.error(f"Error adding face: {e}")


def test() -> None:
    """
    Test face recognition
    """
    print("Testing face recognition...")
    
    if not FACE_RECOGNITION_AVAILABLE:
        print("face-recognition not available, skipping test")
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
                name = recognize_face(frame)
                
                # Display result
                cv2.putText(frame, name, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.imshow('Face Recognition Test', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        stop_camera()
        cv2.destroyAllWindows()
    
    print("Face recognition test complete.")


if __name__ == "__main__":
    test()
