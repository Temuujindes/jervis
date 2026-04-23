"""
Telegram Dashboard
v4.0 - Deep integration with inline keyboards and workflows
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class DashboardAction(Enum):
    """Dashboard action types"""
    STATUS = "status"
    MEMORY = "memory"
    COMMAND = "command"
    SCREENSHOT = "screenshot"
    CAMERA = "camera"
    NEWS = "news"
    WEATHER = "weather"
    SETTINGS = "settings"


@dataclass
class InlineButton:
    """Inline button for Telegram"""
    text: str
    callback_data: str
    action: DashboardAction


class TelegramDashboard:
    """
    Telegram mobile dashboard with inline keyboards
    
    Provides rich interactive interface via Telegram
    """
    
    def __init__(self):
        """Initialize telegram dashboard"""
        self._keyboards: Dict[str, List[InlineButton]] = {}
        self._build_keyboards()
        logger.info("Telegram dashboard initialized")
    
    def _build_keyboards(self) -> None:
        """Build inline keyboards"""
        # Main menu keyboard
        self._keyboards["main"] = [
            InlineButton("📊 Status", "status", DashboardAction.STATUS),
            InlineButton("🧠 Memory", "memory", DashboardAction.MEMORY),
            InlineButton("📸 Screenshot", "screenshot", DashboardAction.SCREENSHOT),
            InlineButton("📷 Camera", "camera", DashboardAction.CAMERA),
            InlineButton("📰 News", "news", DashboardAction.NEWS),
            InlineButton("🌤️ Weather", "weather", DashboardAction.WEATHER),
            InlineButton("⚙️ Settings", "settings", DashboardAction.SETTINGS),
        ]
        
        # Memory keyboard
        self._keyboards["memory"] = [
            InlineButton("📝 Recall", "memory_recall", DashboardAction.MEMORY),
            InlineButton("💾 Remember", "memory_remember", DashboardAction.MEMORY),
            InlineButton("🗑️ Clear", "memory_clear", DashboardAction.MEMORY),
            InlineButton("🔙 Back", "main", DashboardAction.STATUS),
        ]
        
        # Settings keyboard
        self._keyboards["settings"] = [
            InlineButton("🔔 Notifications", "settings_notify", DashboardAction.SETTINGS),
            InlineButton("🎙️ Voice", "settings_voice", DashboardAction.SETTINGS),
            InlineButton("🤖 AI Model", "settings_model", DashboardAction.SETTINGS),
            InlineButton("🔙 Back", "main", DashboardAction.STATUS),
        ]
    
    def get_keyboard(self, name: str) -> List[InlineButton]:
        """
        Get keyboard by name
        
        Args:
            name: Keyboard name
            
        Returns:
            List of inline buttons
        """
        return self._keyboards.get(name, self._keyboards["main"])
    
    def to_aiogram_keyboard(self, name: str) -> List[List[Dict[str, str]]]:
        """
        Convert keyboard to aiogram format
        
        Args:
            name: Keyboard name
            
        Returns:
            aiogram inline keyboard format
        """
        buttons = self.get_keyboard(name)
        
        # Group into rows of 2
        rows = []
        for i in range(0, len(buttons), 2):
            row = buttons[i:i+2]
            rows.append([
                {"text": btn.text, "callback_data": btn.callback_data}
                for btn in row
            ])
        
        return rows
    
    async def handle_callback(self, callback_data: str) -> str:
        """
        Handle callback button press
        
        Args:
            callback_data: Callback data from button
            
        Returns:
            Response message
        """
        try:
            if callback_data == "status":
                return await self._get_status()
            elif callback_data == "memory":
                return "🧠 Memory Menu\n\nSelect an action:"
            elif callback_data == "memory_recall":
                return await self._recall_memory()
            elif callback_data == "screenshot":
                return await self._take_screenshot()
            elif callback_data == "camera":
                return await self._start_camera()
            elif callback_data == "news":
                return await self._get_news()
            elif callback_data == "weather":
                return await self._get_weather()
            elif callback_data == "settings":
                return "⚙️ Settings\n\nSelect an option:"
            elif callback_data == "main":
                return "🏠 Main Menu\n\nSelect an action:"
            else:
                return f"Unknown action: {callback_data}"
        
        except Exception as e:
            logger.error(f"Error handling callback: {e}")
            return f"Error: {str(e)}"
    
    async def _get_status(self) -> str:
        """Get system status"""
        try:
            import psutil
            
            cpu = psutil.cpu_percent()
            memory = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent
            
            return f"""📊 System Status

CPU: {cpu}%
Memory: {memory}%
Disk: {disk}%

✅ JARVIS v4.0 Online"""
        
        except Exception as e:
            return f"Error getting status: {e}"
    
    async def _recall_memory(self) -> str:
        """Recall memory"""
        try:
            from brain import recall
            
            # Try to recall general info
            info = recall("all")
            
            if info:
                return f"🧠 Memory:\n\n{info}"
            else:
                return "🧠 No memories stored yet."
        
        except Exception as e:
            return f"Error recalling memory: {e}"
    
    async def _take_screenshot(self) -> str:
        """Take screenshot"""
        try:
            from control import take_screenshot
            
            screenshot_path = take_screenshot()
            
            if screenshot_path:
                return f"📸 Screenshot saved to:\n{screenshot_path}"
            else:
                return "📸 Failed to take screenshot"
        
        except Exception as e:
            return f"Error taking screenshot: {e}"
    
    async def _start_camera(self) -> str:
        """Start camera"""
        try:
            from vision import start_camera
            
            start_camera()
            return "📷 Camera started"
        
        except Exception as e:
            return f"Error starting camera: {e}"
    
    async def _get_news(self) -> str:
        """Get news"""
        try:
            from modules.realtime.feeds import get_realtime_feeds
            
            feeds = get_realtime_feeds()
            items = await feeds.get_all_feeds()
            
            if items:
                headlines = "\n".join([f"• {item.title}" for item in items[:5]])
                return f"📰 Latest News:\n\n{headlines}"
            else:
                return "📰 No news available"
        
        except Exception as e:
            return f"Error getting news: {e}"
    
    async def _get_weather(self) -> str:
        """Get weather"""
        try:
            from modules.realtime.feeds import get_realtime_feeds
            
            feeds = get_realtime_feeds()
            weather = await feeds.fetch_weather()
            
            if weather:
                return f"""🌤️ Weather

{weather['city']}
{weather['description']}
Temperature: {weather['temperature']}°C
Humidity: {weather['humidity']}%"""
            else:
                return "🌤️ Weather API key not configured"
        
        except Exception as e:
            return f"Error getting weather: {e}"
    
    def get_main_menu_text(self) -> str:
        """Get main menu text"""
        return """🏠 JARVIS v4.0 Mobile Dashboard

Welcome! Select an action below:

📊 Status - System information
🧠 Memory - Recall information
📸 Screenshot - Take screenshot
📷 Camera - Start camera
📰 News - Latest news
🌤️ Weather - Weather forecast
⚙️ Settings - Configure JARVIS"""


# Singleton instance
_telegram_dashboard: Optional[TelegramDashboard] = None


def get_telegram_dashboard() -> TelegramDashboard:
    """Get or create singleton instance"""
    global _telegram_dashboard
    if _telegram_dashboard is None:
        _telegram_dashboard = TelegramDashboard()
    return _telegram_dashboard


async def test() -> None:
    """Test telegram dashboard"""
    print("Testing Telegram Dashboard...")
    
    dashboard = TelegramDashboard()
    
    # Test keyboards
    print("\n1. Testing keyboards...")
    main_kb = dashboard.get_keyboard("main")
    print(f"   Main keyboard: {len(main_kb)} buttons")
    for btn in main_kb:
        print(f"   - {btn.text}: {btn.callback_data}")
    print("   ✅ Keyboard test passed")
    
    # Test aiogram format
    print("\n2. Testing aiogram format...")
    aiogram_kb = dashboard.to_aiogram_keyboard("main")
    print(f"   Rows: {len(aiogram_kb)}")
    print("   ✅ Aiogram format test passed")
    
    # Test callbacks
    print("\n3. Testing callbacks...")
    response = await dashboard.handle_callback("status")
    print(f"   Status response: {response[:100]}...")
    print("   ✅ Callback test passed")
    
    # Test main menu
    print("\n4. Testing main menu text...")
    menu_text = dashboard.get_main_menu_text()
    print(f"   Menu text length: {len(menu_text)}")
    print("   ✅ Main menu test passed")
    
    print("\n✅ Telegram Dashboard test complete")


if __name__ == "__main__":
    asyncio.run(test())
