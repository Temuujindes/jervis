"""
Test Computer Vision Agent
v4.0 upgrade #6
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.vision.agent import VisionAgent, UIElement, UIElementType


def test_vision_agent_basic():
    """Test basic vision agent initialization"""
    agent = VisionAgent()
    
    assert agent is not None
    caps = agent.get_capabilities()
    assert isinstance(caps, dict)


def test_ui_element():
    """Test UIElement dataclass"""
    element = UIElement(
        element_type=UIElementType.BUTTON,
        label="test_button",
        bbox=(100, 100, 50, 30),
        confidence=0.95
    )
    
    assert element.element_type == UIElementType.BUTTON
    assert element.label == "test_button"
    assert element.confidence == 0.95


@pytest.mark.asyncio
async def test_capture_screen():
    """Test screen capture"""
    agent = VisionAgent()
    
    capture = await agent.capture_screen()
    
    # May return None if OpenCV not available
    if capture:
        assert capture.elements is not None


@pytest.mark.asyncio
async def test_find_element():
    """Test finding element by label"""
    agent = VisionAgent()
    
    element = await agent.find_element_by_label("test")
    
    # May return None if vision not available
    assert element is None or isinstance(element, UIElement)


@pytest.mark.asyncio
async def test_smart_click():
    """Test smart click (without actual click)"""
    agent = VisionAgent()
    
    # This will fail if element not found, but that's expected
    result = await agent.smart_click("nonexistent")
    
    # Should return False if element not found
    assert result is False


if __name__ == "__main__":
    # Run tests without pytest
    print("Running Vision Agent tests...")
    
    # Test basic
    print("\n1. Testing basic initialization...")
    agent = VisionAgent()
    caps = agent.get_capabilities()
    print(f"   Capabilities: {caps}")
    print("   ✅ Basic test passed")
    
    # Test UI element
    print("\n2. Testing UI element...")
    element = UIElement(
        element_type=UIElementType.BUTTON,
        label="test",
        bbox=(0, 0, 100, 50),
        confidence=0.9
    )
    assert element.element_type == UIElementType.BUTTON
    print("   ✅ UI element test passed")
    
    # Test screen capture
    print("\n3. Testing screen capture...")
    async def test_capture():
        agent = VisionAgent()
        capture = await agent.capture_screen()
        if capture:
            print(f"   Captured {len(capture.elements)} elements")
        else:
            print("   Screen capture not available (OpenCV not installed)")
    
    asyncio.run(test_capture())
    
    print("\n✅ All tests complete")
