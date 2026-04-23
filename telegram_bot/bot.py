"""
Telegram Bot Module
Remote control JARVIS from Telegram (using aiogram)
"""

import logging
import threading
import sys
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent))

logger = logging.getLogger(__name__)

try:
    from aiogram import Bot, Dispatcher, types
    from aiogram.filters import Command
    from aiogram.types import Message
    TELEGRAM_AVAILABLE = True
except ImportError as e:
    TELEGRAM_AVAILABLE = False
    logger.warning(f"aiogram not available: {e}")

from config import TELEGRAM_ENABLED, TELEGRAM_TOKEN, TELEGRAM_ALLOWED_USERS


# Global bot instance
_bot = None
_dispatcher = None
_running = False


def _check_user(user_id: int) -> bool:
    """
    Check if user is allowed
    
    Args:
        user_id (int): Telegram user ID
        
    Returns:
        bool: True if allowed
    """
    if not TELEGRAM_ALLOWED_USERS:
        return True  # Allow all if no restrictions (dev mode)
    return user_id in TELEGRAM_ALLOWED_USERS


async def _start_command(message: types.Message) -> None:
    """
    Handle /start command
    """
    if not _check_user(message.from_user.id):
        await message.answer("⛔ Unauthorized.")
        logger.warning(f"Unauthorized access attempt from user_id: {message.from_user.id}")
        return
    
    logger.info(f"/start from user_id: {message.from_user.id}")
    await message.answer("🤖 JARVIS online. How can I help you, sir?")


async def _status_command(message: types.Message) -> None:
    """
    Handle /status command
    """
    if not _check_user(message.from_user.id):
        await message.answer("⛔ Unauthorized.")
        return
    
    try:
        import psutil
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory()
        ram_used = ram.used / (1024**3)
        ram_total = ram.total / (1024**3)
        
        # Calculate uptime (approximate)
        uptime = time.time() - psutil.boot_time()
        hours = int(uptime // 3600)
        minutes = int((uptime % 3600) // 60)
        
        status = f"""🟢 JARVIS Status Report
────────────────────
🧠 AI Brain: Online
💾 Memory: Active
🖥 Desktop: Ready
🌐 Browser: Ready
📡 Telegram: Connected

💻 System:
CPU: {cpu}%
RAM: {ram_used:.1f} GB / {ram_total:.1f} GB
Uptime: {hours}h {minutes}m"""
        
        await message.answer(status)
        logger.info(f"/status from user_id: {message.from_user.id}")
    except Exception as e:
        logger.error(f"Error in /status: {e}")
        await message.answer(f"Error: {str(e)}")


async def _screenshot_command(message: types.Message) -> None:
    """
    Handle /screenshot command
    """
    if not _check_user(message.from_user.id):
        await message.answer("⛔ Unauthorized.")
        return
    
    try:
        from control.desktop import take_screenshot
        from datetime import datetime
        
        logger.info(f"/screenshot from user_id: {message.from_user.id}")
        await message.answer("📸 Taking screenshot...")
        
        screenshot_path = take_screenshot()
        
        if screenshot_path:
            with open(screenshot_path, 'rb') as photo:
                await message.answer_photo(photo, caption=f"Screenshot - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            await message.answer("✅ Screenshot captured, sir.")
        else:
            await message.answer("❌ Failed to capture screenshot.")
    except Exception as e:
        logger.error(f"Error in /screenshot: {e}")
        await message.answer(f"❌ Error: {str(e)}")


async def _camera_command(message: types.Message) -> None:
    """
    Handle /camera command
    """
    if not _check_user(message.from_user.id):
        await message.answer("⛔ Unauthorized.")
        return
    
    try:
        from vision.camera import start_camera, get_frame, stop_camera
        from datetime import datetime
        from config import CAMERA_ENABLED
        
        if not CAMERA_ENABLED:
            await message.answer("⚠️ Camera disabled in config.")
            return
        
        logger.info(f"/camera from user_id: {message.from_user.id}")
        await message.answer("📷 Capturing camera frame...")
        
        if start_camera():
            frame = get_frame()
            if frame is not None:
                filename = f"camera_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                import cv2
                cv2.imwrite(filename, frame)
                
                with open(filename, 'rb') as photo:
                    await message.answer_photo(photo, caption=f"Camera capture - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
                stop_camera()
                await message.answer("✅ Camera frame captured, sir.")
            else:
                await message.answer("❌ Failed to capture frame.")
        else:
            await message.answer("❌ Failed to start camera.")
    except Exception as e:
        logger.error(f"Error in /camera: {e}")
        await message.answer(f"❌ Error: {str(e)}")


async def _help_command(message: types.Message) -> None:
    """
    Handle /help command
    """
    if not _check_user(message.from_user.id):
        await message.answer("⛔ Unauthorized.")
        return
    
    help_text = """🤖 JARVIS Commands

━━━ System Commands ━━━
/start - Initialize JARVIS
/status - System status report
/screenshot - Take screenshot
/camera - Capture webcam frame
/help - Show this help

━━━ Text Commands ━━━
Any text message will be processed as a command:

• "open notepad" - Launch application
• "close chrome" - Close application
• "type Hello World" - Type text
• "search Python tutorial" - Web search
• "go to youtube.com" - Open URL
• "create file report.txt" - Create file
• "read file report.txt" - Read file
• "remember I like dark mode" - Remember info
• "who am I" - Recall information
• "what is AI" - AI chat
• "take screenshot" - Take screenshot

━━━ Examples ━━━
User: "open notepad"
JARVIS: "✅ Opening Notepad, sir."

User: "search Python tutorial"
JARVIS: "✅ Searching Python tutorial in browser."

User: "remember I like dark mode"
JARVIS: "✅ I'll remember that, sir."

━━━ Security ━━━
Only authorized users can control JARVIS.
Configure TELEGRAM_ALLOWED_USERS in config.py."""
    
    await message.answer(help_text)
    logger.info(f"/help from user_id: {message.from_user.id}")


async def _message_handler(message: types.Message) -> None:
    """
    Handle text messages
    """
    if not _check_user(message.from_user.id):
        await message.answer("⛔ Unauthorized.")
        logger.warning(f"Unauthorized message from user_id: {message.from_user.id}: {message.text}")
        return
    
    user_message = message.text
    logger.info(f"Message from user_id {message.from_user.id}: {user_message}")
    
    try:
        # Parse intent
        from agent import parse
        parsed = parse(user_message)
        
        # Execute intent
        from agent import execute
        from brain import get_history
        history = get_history()
        result = execute(parsed, history)
        
        # Format response
        intent = parsed.get('intent', 'ai_chat')
        if intent == 'ai_chat':
            response = result
        elif intent == 'screenshot':
            # Special handling for screenshot
            from control.desktop import take_screenshot
            from datetime import datetime
            screenshot_path = take_screenshot()
            if screenshot_path:
                with open(screenshot_path, 'rb') as photo:
                    await message.answer_photo(photo, caption=f"Screenshot - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                response = "✅ Screenshot captured, sir."
            else:
                response = "❌ Failed to capture screenshot."
        else:
            response = f"✅ {result}"
        
        await message.answer(response)
        logger.info(f"Response to user_id {message.from_user.id}: {response}")
        
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        await message.answer(f"❌ Error: {str(e)}")


def start_bot() -> None:
    """
    Start Telegram bot in background thread
    """
    global _bot, _dispatcher, _running
    
    if not TELEGRAM_ENABLED:
        logger.warning("Telegram bot disabled in config")
        return
    
    if not TELEGRAM_AVAILABLE:
        logger.error("aiogram not available")
        return
    
    if not TELEGRAM_TOKEN:
        logger.error("TELEGRAM_TOKEN not configured")
        return
    
    if _running:
        logger.warning("Telegram bot already running")
        return
    
    def _bot_thread():
        """
        Background thread for bot
        """
        global _bot, _dispatcher, _running
        try:
            # Create new event loop for this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Create bot and dispatcher
            _bot = Bot(token=TELEGRAM_TOKEN)
            _dispatcher = Dispatcher()
            
            # Register handlers
            _dispatcher.message.register(_start_command, Command("start"))
            _dispatcher.message.register(_status_command, Command("status"))
            _dispatcher.message.register(_screenshot_command, Command("screenshot"))
            _dispatcher.message.register(_camera_command, Command("camera"))
            _dispatcher.message.register(_help_command, Command("help"))
            _dispatcher.message.register(_message_handler)
            
            _running = True
            logger.info("Telegram bot started")
            
            # Run polling
            loop.run_until_complete(_dispatcher.start_polling(_bot))
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            _running = False
    
    thread = threading.Thread(target=_bot_thread, daemon=True)
    thread.start()


def stop_bot() -> None:
    """
    Stop Telegram bot gracefully
    """
    global _running, _bot, _dispatcher
    
    if not _running:
        return
    
    try:
        if _dispatcher:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_dispatcher.stop_polling())
        if _bot:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_bot.session.close())
        _running = False
        logger.info("Telegram bot stopped")
    except Exception as e:
        logger.error(f"Error stopping bot: {e}")


async def _send_message_async(text: str) -> None:
    """
    Async helper to send message to all allowed users
    
    Args:
        text (str): Message to send
    """
    if not TELEGRAM_ALLOWED_USERS:
        return
    
    for user_id in TELEGRAM_ALLOWED_USERS:
        try:
            await _bot.send_message(chat_id=user_id, text=text)
        except Exception as e:
            logger.error(f"Error sending message to {user_id}: {e}")


def send_message(text: str) -> None:
    """
    Send message to all allowed users
    
    Args:
        text (str): Message to send
    """
    if not TELEGRAM_AVAILABLE or not _bot:
        logger.warning("Telegram bot not available")
        return
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(_send_message_async(text))
    except Exception as e:
        logger.error(f"Error sending message: {e}")


async def _send_photo_async(image_path: str) -> None:
    """
    Async helper to send photo to all allowed users
    
    Args:
        image_path (str): Path to image
    """
    if not TELEGRAM_ALLOWED_USERS:
        return
    
    for user_id in TELEGRAM_ALLOWED_USERS:
        try:
            with open(image_path, 'rb') as photo:
                await _bot.send_photo(chat_id=user_id, photo=photo)
        except Exception as e:
            logger.error(f"Error sending photo to {user_id}: {e}")


def send_photo(image_path: str) -> None:
    """
    Send photo to all allowed users
    
    Args:
        image_path (str): Path to image
    """
    if not TELEGRAM_AVAILABLE or not _bot:
        logger.warning("Telegram bot not available")
        return
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(_send_photo_async(image_path))
    except Exception as e:
        logger.error(f"Error sending photo: {e}")


def test() -> None:
    """
    Test Telegram bot initialization
    """
    print("Testing Telegram bot...")
    
    if not TELEGRAM_AVAILABLE:
        print("❌ aiogram not available")
        return
    
    if not TELEGRAM_ENABLED:
        print("⚠️  Telegram bot disabled in config")
        print("   Set TELEGRAM_ENABLED = True in config.py to enable")
        return
    
    if not TELEGRAM_TOKEN:
        print("❌ TELEGRAM_TOKEN not configured")
        print("\n📱 Setup Instructions:")
        print("1. Open Telegram → search @BotFather")
        print("2. Send /newbot")
        print("3. Choose name: 'My JARVIS'")
        print("4. Choose username: 'myjarvis_bot'")
        print("5. Copy the token → paste in config.py TELEGRAM_TOKEN")
        print("6. Get your user_id:")
        print("   → search @userinfobot in Telegram")
        print("   → send /start")
        print("   → copy your id → paste in TELEGRAM_ALLOWED_USERS")
        print("7. Set TELEGRAM_ENABLED = True in config.py")
        print("8. Restart JARVIS")
        return
    
    print("✅ Telegram bot initialized")
    print(f"   Token: {TELEGRAM_TOKEN[:10]}...{TELEGRAM_TOKEN[-4:]}")
    print(f"   Allowed users: {TELEGRAM_ALLOWED_USERS if TELEGRAM_ALLOWED_USERS else 'All (dev mode)'}")
    print("\n📱 To test:")
    print("1. Open Telegram")
    print("2. Search for your bot")
    print("3. Send /start")
    print("4. Send commands to test")


if __name__ == "__main__":
    test()
