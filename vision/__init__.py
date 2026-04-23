"""
Vision Module
Camera, face recognition, object detection, emotion, gesture, motion, OCR
"""

from .camera import start_camera, get_frame, stop_camera, test
from .face_recognition_module import recognize_face, add_face, test
from .object_detection import detect_objects, test
from .emotion import detect_emotion, test
from .gesture import detect_gesture, test
from .motion import start_motion_detection, test
from .ocr import read_text, test

__all__ = ['start_camera', 'get_frame', 'stop_camera', 'test', 'recognize_face', 'add_face', 'detect_objects', 'detect_emotion', 'detect_gesture', 'start_motion_detection', 'read_text']
