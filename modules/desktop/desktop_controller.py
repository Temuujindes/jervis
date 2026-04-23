"""
Desktop Controller for JARVIS
Handles keyboard, mouse, and application control
"""

import subprocess
import logging
import os
from pathlib import Path
from typing import Optional
import time

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False

from config import DESKTOP_CONTROL_ENABLED, MOUSE_SPEED, KEYBOARD_DELAY

logger = logging.getLogger(__name__)


class DesktopController:
    """
    Controls desktop operations: keyboard, mouse, applications
    """
    
    def __init__(self):
        """
        Initialize desktop controller
        """
        self.enabled = DESKTOP_CONTROL_ENABLED
        self.mouse_speed = MOUSE_SPEED
        self.keyboard_delay = KEYBOARD_DELAY
        
        # Common Windows applications
        self.app_map = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "edge": "msedge.exe",
            "explorer": "explorer.exe",
            "cmd": "cmd.exe",
            "powershell": "powershell.exe",
            "word": "winword.exe",
            "excel": "excel.exe",
            "paint": "mspaint.exe"
        }
        
        if not PYAUTOGUI_AVAILABLE:
            logger.warning("pyautogui not available, mouse/keyboard control disabled")
        
        logger.info(f"Desktop controller initialized (enabled: {self.enabled})")
    
    def open_application(self, app_name: str) -> str:
        """
        Open an application
        
        Args:
            app_name (str): Name of application to open
            
        Returns:
            str: Result message
        """
        if not self.enabled:
            return "Desktop control is disabled"
        
        try:
            app_name_lower = app_name.lower().strip()
            
            # Check if it's a known app
            if app_name_lower in self.app_map:
                executable = self.app_map[app_name_lower]
                subprocess.Popen(executable, shell=True)
                return f"Opened {app_name}"
            
            # Try to open directly
            try:
                subprocess.Popen(app_name, shell=True)
                return f"Attempted to open {app_name}"
            except FileNotFoundError:
                return f"Could not find application: {app_name}"
                
        except Exception as e:
            logger.error(f"Error opening application: {e}")
            return f"Error opening {app_name}: {str(e)}"
    
    def click(self, target: str) -> str:
        """
        Click at specified location or element
        
        Args:
            target (str): Target location (x,y or element name)
            
        Returns:
            str: Result message
        """
        if not self.enabled or not PYAUTOGUI_AVAILABLE:
            return "Mouse control not available"
        
        try:
            # Try to parse coordinates
            if "," in target:
                x, y = map(int, target.split(","))
                pyautogui.click(x, y)
                return f"Clicked at ({x}, {y})"
            
            # Try to find image
            # This is simplified - production would use image recognition
            return f"Click target: {target} (image recognition not implemented)"
            
        except Exception as e:
            logger.error(f"Error clicking: {e}")
            return f"Error clicking: {str(e)}"
    
    def type_text(self, text: str) -> str:
        """
        Type text using keyboard
        
        Args:
            text (str): Text to type
            
        Returns:
            str: Result message
        """
        if not self.enabled or not PYAUTOGUI_AVAILABLE:
            return "Keyboard control not available"
        
        try:
            pyautogui.write(text, interval=self.keyboard_delay)
            return f"Typed: {text}"
        except Exception as e:
            logger.error(f"Error typing: {e}")
            return f"Error typing: {str(e)}"
    
    def press_key(self, key: str) -> str:
        """
        Press a keyboard key
        
        Args:
            key (str): Key to press
            
        Returns:
            str: Result message
        """
        if not self.enabled or not PYAUTOGUI_AVAILABLE:
            return "Keyboard control not available"
        
        try:
            pyautogui.press(key)
            return f"Pressed: {key}"
        except Exception as e:
            logger.error(f"Error pressing key: {e}")
            return f"Error pressing key: {str(e)}"
    
    def move_mouse(self, x: int, y: int) -> str:
        """
        Move mouse to coordinates
        
        Args:
            x (int): X coordinate
            y (int): Y coordinate
            
        Returns:
            str: Result message
        """
        if not self.enabled or not PYAUTOGUI_AVAILABLE:
            return "Mouse control not available"
        
        try:
            pyautogui.moveTo(x, y, duration=self.mouse_speed / 100)
            return f"Moved mouse to ({x}, {y})"
        except Exception as e:
            logger.error(f"Error moving mouse: {e}")
            return f"Error moving mouse: {str(e)}"
    
    def take_screenshot(self, save_path: Optional[str] = None) -> str:
        """
        Take a screenshot
        
        Args:
            save_path (Optional[str]): Path to save screenshot
            
        Returns:
            str: Result message
        """
        if not self.enabled or not PYAUTOGUI_AVAILABLE:
            return "Screenshot not available"
        
        try:
            if save_path is None:
                save_path = str(Path.home() / "Desktop" / f"screenshot_{int(time.time())}.png")
            
            pyautogui.screenshot(save_path)
            return f"Screenshot saved to {save_path}"
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return f"Error taking screenshot: {str(e)}"
    
    def get_mouse_position(self) -> tuple:
        """
        Get current mouse position
        
        Returns:
            tuple: (x, y) coordinates
        """
        if not self.enabled or not PYAUTOGUI_AVAILABLE:
            return (0, 0)
        
        try:
            return pyautogui.position()
        except Exception as e:
            logger.error(f"Error getting mouse position: {e}")
            return (0, 0)
    
    def hotkey(self, *keys: str) -> str:
        """
        Press a combination of keys (hotkey)
        
        Args:
            *keys: Keys to press together
            
        Returns:
            str: Result message
        """
        if not self.enabled or not PYAUTOGUI_AVAILABLE:
            return "Keyboard control not available"
        
        try:
            pyautogui.hotkey(*keys)
            return f"Pressed hotkey: {'+'.join(keys)}"
        except Exception as e:
            logger.error(f"Error pressing hotkey: {e}")
            return f"Error pressing hotkey: {str(e)}"
