"""
OCR Module
Tesseract for text reading from images
"""

import logging
from typing import Optional
import numpy as np

logger = logging.getLogger(__name__)

try:
    import pytesseract
    PYTESSERACT_AVAILABLE = True
except ImportError:
    PYTESSERACT_AVAILABLE = False
    logger.warning("pytesseract not available")


def read_text(frame: np.ndarray) -> str:
    """
    Read text from frame using OCR
    
    Args:
        frame (np.ndarray): Camera frame
        
    Returns:
        str: Extracted text
    """
    if not PYTESSERACT_AVAILABLE:
        logger.warning("pytesseract not available")
        return ""
    
    try:
        # Convert to grayscale for better OCR
        import cv2
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply threshold for better text extraction
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Extract text
        text = pytesseract.image_to_string(thresh)
        
        logger.debug(f"OCR extracted: {text[:50]}...")
        return text.strip()
    except Exception as e:
        logger.error(f"Error reading text: {e}")
        return ""


def test() -> None:
    """
    Test OCR
    """
    print("Testing OCR...")
    
    if not PYTESSERACT_AVAILABLE:
        print("pytesseract not available, skipping test")
        return
    
    from .camera import start_camera, get_frame, stop_camera
    
    if not start_camera():
        print("Failed to start camera")
        return
    
    print("Camera started. Point at text and press 'q' to quit...")
    
    try:
        import cv2
        while True:
            frame = get_frame()
            if frame is not None:
                text = read_text(frame)
                
                # Display result
                if text:
                    cv2.putText(frame, text[:50], (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                else:
                    cv2.putText(frame, "No text detected", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                cv2.imshow('OCR Test', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        stop_camera()
        cv2.destroyAllWindows()
    
    print("OCR test complete.")


if __name__ == "__main__":
    test()
