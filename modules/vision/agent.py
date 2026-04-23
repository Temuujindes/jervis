"""
Computer Vision Agent
v4.0 - OpenCV + YOLO + pytesseract for vision-based interaction
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class UIElementType(Enum):
    """UI element types"""
    BUTTON = "button"
    TEXT_FIELD = "text_field"
    LINK = "link"
    IMAGE = "image"
    MENU = "menu"
    WINDOW = "window"


@dataclass
class UIElement:
    """Detected UI element"""
    element_type: UIElementType
    label: str
    bbox: Tuple[int, int, int, int]  # x, y, width, height
    confidence: float


@dataclass
class ScreenCapture:
    """Screen capture result"""
    image: Any  # numpy array
    timestamp: float
    elements: List[UIElement]


class VisionAgent:
    """
    Computer vision agent for UI interaction
    
    Uses OpenCV for screen capture, YOLO for object detection,
    and pytesseract for OCR text recognition
    """
    
    def __init__(self):
        """Initialize vision agent"""
        self._opencv_available = False
        self._yolo_available = False
        self._tesseract_available = False
        
        # Check dependencies
        try:
            import cv2
            self._opencv_available = True
            logger.info("OpenCV available")
        except ImportError:
            logger.warning("OpenCV not available")
        
        try:
            from ultralytics import YOLO
            self._yolo_available = True
            logger.info("YOLO available")
        except ImportError:
            logger.warning("YOLO not available")
        
        try:
            import pytesseract
            self._tesseract_available = True
            logger.info("Tesseract OCR available")
        except ImportError:
            logger.warning("Tesseract OCR not available")
        
        # Initialize models if available
        self._yolo_model = None
        if self._yolo_available:
            try:
                from ultralytics import YOLO
                self._yolo_model = YOLO("yolov8n.pt")  # Nano model for speed
                logger.info("YOLO model loaded")
            except Exception as e:
                logger.warning(f"Failed to load YOLO model: {e}")
    
    async def capture_screen(self) -> Optional[ScreenCapture]:
        """
        Capture screen using OpenCV
        
        Returns:
            ScreenCapture with image and detected elements
        """
        if not self._opencv_available:
            logger.warning("OpenCV not available for screen capture")
            return None
        
        try:
            import cv2
            import numpy as np
            from PIL import ImageGrab
            import time
            
            # Capture screen
            screenshot = ImageGrab.grab()
            image = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            # Detect UI elements
            elements = await self._detect_ui_elements(image)
            
            return ScreenCapture(
                image=image,
                timestamp=time.time(),
                elements=elements
            )
        
        except Exception as e:
            logger.error(f"Error capturing screen: {e}")
            return None
    
    async def _detect_ui_elements(self, image: Any) -> List[UIElement]:
        """
        Detect UI elements in image
        
        Args:
            image: OpenCV image
            
        Returns:
            List of detected UI elements
        """
        elements = []
        
        # Use YOLO for object detection
        if self._yolo_available and self._yolo_model:
            try:
                results = self._yolo_model(image, verbose=False)
                
                for result in results:
                    boxes = result.boxes
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].tolist()
                        confidence = box.conf[0].tolist()
                        class_id = int(box.cls[0].tolist())
                        
                        # Map YOLO classes to UI element types
                        element_type = self._map_yolo_class(class_id)
                        label = f"element_{class_id}"
                        
                        elements.append(UIElement(
                            element_type=element_type,
                            label=label,
                            bbox=(int(x1), int(y1), int(x2-x1), int(y2-y1)),
                            confidence=confidence
                        ))
            except Exception as e:
                logger.error(f"Error in YOLO detection: {e}")
        
        # Use OCR for text detection
        if self._tesseract_available:
            try:
                import pytesseract
                
                # Convert to grayscale for OCR
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                
                # Get text
                text = pytesseract.image_to_string(gray)
                
                if text.strip():
                    # Add as text field element
                    elements.append(UIElement(
                        element_type=UIElementType.TEXT_FIELD,
                        label=text.strip()[:50],  # Truncate long text
                        bbox=(0, 0, image.shape[1], image.shape[0]),
                        confidence=0.9
                    ))
            except Exception as e:
                logger.error(f"Error in OCR: {e}")
        
        return elements
    
    def _map_yolo_class(self, class_id: int) -> UIElementType:
        """
        Map YOLO class ID to UI element type
        
        Args:
            class_id: YOLO class ID
            
        Returns:
            UI element type
        """
        # Simplified mapping - would need actual YOLO class names
        common_classes = {
            0: UIElementType.BUTTON,
            1: UIElementType.TEXT_FIELD,
            2: UIElementType.LINK,
            3: UIElementType.IMAGE,
        }
        
        return common_classes.get(class_id, UIElementType.BUTTON)
    
    async def find_element_by_label(self, label: str) -> Optional[UIElement]:
        """
        Find UI element by label
        
        Args:
            label: Label to search for
            
        Returns:
            UIElement if found, None otherwise
        """
        capture = await self.capture_screen()
        if not capture:
            return None
        
        for element in capture.elements:
            if label.lower() in element.label.lower():
                return element
        
        return None
    
    async def smart_click(self, label: str) -> bool:
        """
        Click on UI element by label
        
        Args:
            label: Label of element to click
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import pyautogui
            
            element = await self.find_element_by_label(label)
            if not element:
                logger.warning(f"Element not found: {label}")
                return False
            
            # Calculate center of bounding box
            x, y, w, h = element.bbox
            center_x = x + w // 2
            center_y = y + h // 2
            
            # Click
            pyautogui.click(center_x, center_y)
            logger.info(f"Clicked on element: {label} at ({center_x}, {center_y})")
            
            return True
        
        except Exception as e:
            logger.error(f"Error in smart click: {e}")
            return False
    
    async def smart_type(self, label: str, text: str) -> bool:
        """
        Type text into UI element by label
        
        Args:
            label: Label of element
            text: Text to type
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import pyautogui
            
            element = await self.find_element_by_label(label)
            if not element:
                logger.warning(f"Element not found: {label}")
                return False
            
            # Click first to focus
            x, y, w, h = element.bbox
            center_x = x + w // 2
            center_y = y + h // 2
            pyautogui.click(center_x, center_y)
            
            # Type text
            pyautogui.write(text)
            logger.info(f"Typed '{text}' into element: {label}")
            
            return True
        
        except Exception as e:
            logger.error(f"Error in smart type: {e}")
            return False
    
    def get_capabilities(self) -> Dict[str, bool]:
        """
        Get vision agent capabilities
        
        Returns:
            Dict of available capabilities
        """
        return {
            "screen_capture": self._opencv_available,
            "object_detection": self._yolo_available,
            "ocr": self._tesseract_available,
            "smart_click": self._opencv_available,
            "smart_type": self._opencv_available
        }


# Singleton instance
_vision_agent: Optional[VisionAgent] = None


def get_vision_agent() -> VisionAgent:
    """Get or create singleton instance"""
    global _vision_agent
    if _vision_agent is None:
        _vision_agent = VisionAgent()
    return _vision_agent


async def test() -> None:
    """Test vision agent"""
    print("Testing Vision Agent...")
    
    agent = get_vision_agent()
    
    # Test capabilities
    print("\n1. Testing capabilities...")
    caps = agent.get_capabilities()
    for k, v in caps.items():
        print(f"   {k}: {v}")
    
    # Test screen capture
    print("\n2. Testing screen capture...")
    capture = await agent.capture_screen()
    if capture:
        print(f"   Captured screen with {len(capture.elements)} elements")
        for elem in capture.elements[:3]:
            print(f"   - {elem.element_type.value}: {elem.label}")
    else:
        print("   Screen capture not available")
    
    print("\n✅ Vision Agent test complete")


if __name__ == "__main__":
    asyncio.run(test())
