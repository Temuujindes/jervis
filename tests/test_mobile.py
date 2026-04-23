"""
Test Mobile Dashboard
v4.0 upgrade #9
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.mobile.telegram_dashboard import TelegramDashboard, InlineButton, DashboardAction


def test_inline_button():
    """Test InlineButton dataclass"""
    button = InlineButton(
        text="Test",
        callback_data="test",
        action=DashboardAction.STATUS
    )
    
    assert button.text == "Test"
    assert button.action == DashboardAction.STATUS


def test_get_keyboard():
    """Test getting keyboard"""
    dashboard = TelegramDashboard()
    
    keyboard = dashboard.get_keyboard("main")
    
    assert isinstance(keyboard, list)
    assert len(keyboard) > 0


def test_aiogram_keyboard():
    """Test aiogram keyboard format"""
    dashboard = TelegramDashboard()
    
    keyboard = dashboard.to_aiogram_keyboard("main")
    
    assert isinstance(keyboard, list)
    assert all(isinstance(row, list) for row in keyboard)


@pytest.mark.asyncio
async def test_handle_callback():
    """Test callback handling"""
    dashboard = TelegramDashboard()
    
    response = await dashboard.handle_callback("main")
    
    assert isinstance(response, str)
    assert "Main Menu" in response


@pytest.mark.asyncio
async def test_get_status():
    """Test status callback"""
    dashboard = TelegramDashboard()
    
    response = await dashboard.handle_callback("status")
    
    assert isinstance(response, str)
    assert "Status" in response


def test_main_menu_text():
    """Test main menu text"""
    dashboard = TelegramDashboard()
    
    text = dashboard.get_main_menu_text()
    
    assert isinstance(text, str)
    assert "JARVIS" in text


if __name__ == "__main__":
    # Run tests without pytest
    print("Running Mobile Dashboard tests...")
    
    # Test inline button
    print("\n1. Testing inline button...")
    button = InlineButton("Test", "test", DashboardAction.STATUS)
    assert button.text == "Test"
    print("   ✅ Inline button test passed")
    
    # Test get keyboard
    print("\n2. Testing get keyboard...")
    dashboard = TelegramDashboard()
    keyboard = dashboard.get_keyboard("main")
    print(f"   Buttons: {len(keyboard)}")
    print("   ✅ Get keyboard test passed")
    
    # Test aiogram format
    print("\n3. Testing aiogram format...")
    aiogram_kb = dashboard.to_aiogram_keyboard("main")
    print(f"   Rows: {len(aiogram_kb)}")
    print("   ✅ Aiogram format test passed")
    
    # Test callback
    print("\n4. Testing callback...")
    async def test_callback():
        dashboard = TelegramDashboard()
        response = await dashboard.handle_callback("main")
        assert "Main Menu" in response
        print("   ✅ Callback test passed")
    
    asyncio.run(test_callback())
    
    # Test main menu text
    print("\n5. Testing main menu text...")
    text = dashboard.get_main_menu_text()
    assert "JARVIS" in text
    print("   ✅ Main menu text test passed")
    
    print("\n✅ All tests complete")
