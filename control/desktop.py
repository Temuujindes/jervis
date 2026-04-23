"""
Desktop Control Module
pyautogui for desktop automation
"""

import logging
import subprocess
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
    pyautogui.FAILSAFE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    logger.warning("pyautogui not available")

from config import APPS


def open_app(name: str) -> str:
    """
    Open application by name
    
    Args:
        name (str): Application name
        
    Returns:
        str: Status message
    """
    try:
        # Normalize name
        name_lower = name.lower()
        
        # Check if in APPS map
        if name_lower in APPS:
            app_path = APPS[name_lower]
            subprocess.Popen(app_path, shell=True)
            return f"Opening {name}..."
        
        # Try to open directly
        subprocess.Popen(name, shell=True)
        return f"Opening {name}..."
    except Exception as e:
        logger.error(f"Error opening app: {e}")
        return f"Failed to open {name}: {str(e)}"


def close_app(name: str) -> str:
    """
    Close application by name
    
    Args:
        name (str): Application name
        
    Returns:
        str: Status message
    """
    try:
        subprocess.run(f"taskkill /f /im {name}.exe", shell=True)
        return f"Closed {name}"
    except Exception as e:
        logger.error(f"Error closing app: {e}")
        return f"Failed to close {name}: {str(e)}"


def type_text(text: str) -> str:
    """
    Type text using keyboard
    
    Args:
        text (str): Text to type
        
    Returns:
        str: Status message
    """
    if not PYAUTOGUI_AVAILABLE:
        return "pyautogui not available"
    
    try:
        pyautogui.write(text)
        return f"Typed: {text[:30]}..."
    except Exception as e:
        logger.error(f"Error typing text: {e}")
        return f"Failed to type: {str(e)}"


def press_key(key: str) -> str:
    """
    Press keyboard key
    
    Args:
        key (str): Key to press
        
    Returns:
        str: Status message
    """
    if not PYAUTOGUI_AVAILABLE:
        return "pyautogui not available"
    
    try:
        pyautogui.press(key)
        return f"Pressed: {key}"
    except Exception as e:
        logger.error(f"Error pressing key: {e}")
        return f"Failed to press {key}: {str(e)}"


def move_mouse(x: int, y: int) -> str:
    """
    Move mouse to position
    
    Args:
        x (int): X coordinate
        y (int): Y coordinate
        
    Returns:
        str: Status message
    """
    if not PYAUTOGUI_AVAILABLE:
        return "pyautogui not available"
    
    try:
        pyautogui.moveTo(x, y)
        return f"Moved mouse to ({x}, {y})"
    except Exception as e:
        logger.error(f"Error moving mouse: {e}")
        return f"Failed to move mouse: {str(e)}"


def click(x: Optional[int] = None, y: Optional[int] = None) -> str:
    """
    Click mouse at position
    
    Args:
        x (int): X coordinate (optional)
        y (int): Y coordinate (optional)
        
    Returns:
        str: Status message
    """
    if not PYAUTOGUI_AVAILABLE:
        return "pyautogui not available"
    
    try:
        if x is not None and y is not None:
            pyautogui.click(x, y)
            return f"Clicked at ({x}, {y})"
        else:
            pyautogui.click()
            return "Clicked"
    except Exception as e:
        logger.error(f"Error clicking: {e}")
        return f"Failed to click: {str(e)}"


def take_screenshot() -> str:
    """
    Take screenshot
    
    Returns:
        str: Status message
    """
    if not PYAUTOGUI_AVAILABLE:
        return "pyautogui not available"
    
    try:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        pyautogui.screenshot(filename)
        return f"Screenshot saved: {filename}"
    except Exception as e:
        logger.error(f"Error taking screenshot: {e}")
        return f"Failed to take screenshot: {str(e)}"


def test() -> None:
    """
    Test desktop control
    """
    print("Testing desktop control...")
    
    # Open notepad
    print(open_app("notepad"))
    
    import time
    time.sleep(1)
    
    # Type text
    print(type_text("Hello Jarvis"))
    
    time.sleep(1)
    
    # Close notepad
    print(close_app("notepad"))
    
    print("Desktop control test complete.")


if __name__ == "__main__":
    test()
