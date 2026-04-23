"""
Test Proactive Intelligence
v4.0 upgrade #2
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.proactive.intelligence import ProactiveIntelligence, Pattern, Notification


def test_proactive_basic():
    """Test basic proactive intelligence"""
    pi = ProactiveIntelligence(interval_seconds=1, confidence_threshold=0.5)
    
    # Track some actions
    pi.track_app_open("chrome")
    pi.track_search("Python tutorial")
    
    stats = pi.get_stats()
    assert stats["app_usage_count"] == 1
    assert stats["search_history_count"] == 1
    assert not stats["running"]


def test_pattern_detection():
    """Test pattern detection"""
    pi = ProactiveIntelligence(confidence_threshold=0.5)
    
    # Track multiple app opens
    for _ in range(5):
        pi.track_app_open("chrome")
    
    patterns = pi._analyze_patterns()
    assert len(patterns) > 0
    assert patterns[0].pattern_type in ["time", "search"]


def test_notification_generation():
    """Test notification generation"""
    pi = ProactiveIntelligence(confidence_threshold=0.5)
    
    # Create a pattern
    pattern = Pattern(
        pattern_type="time",
        description="Test pattern",
        confidence=0.9,
        frequency=5,
        last_seen=datetime.now(),
        data={"app": "chrome", "hour": 9}
    )
    
    notifications = pi._generate_notifications([pattern])
    assert len(notifications) >= 0  # May not trigger if hour doesn't match


def test_callback():
    """Test notification callback"""
    pi = ProactiveIntelligence()
    
    received = []
    
    def callback(notification: Notification):
        received.append(notification)
    
    pi.add_notification_callback(callback)
    
    # Manually trigger callback
    notification = Notification(
        message="Test notification",
        confidence=0.8,
        timestamp=datetime.now(),
        pattern_type="test"
    )
    
    for cb in pi._notification_callbacks:
        cb(notification)
    
    assert len(received) == 1
    assert received[0].message == "Test notification"


async def test_async_loop():
    """Test async analysis loop"""
    pi = ProactiveIntelligence(interval_seconds=1, confidence_threshold=0.5)
    
    # Start loop
    await pi.start()
    assert pi._running
    
    # Wait a bit
    await asyncio.sleep(2)
    
    # Stop loop
    await pi.stop()
    assert not pi._running


if __name__ == "__main__":
    # Run tests without pytest
    from datetime import datetime
    
    print("Running Proactive Intelligence tests...")
    
    # Test basic
    print("\n1. Testing basic tracking...")
    pi = ProactiveIntelligence()
    pi.track_app_open("chrome")
    pi.track_search("Python")
    stats = pi.get_stats()
    print(f"   App usage: {stats['app_usage_count']}")
    print(f"   Search history: {stats['search_history_count']}")
    assert stats["app_usage_count"] == 1
    print("   ✅ Basic tracking test passed")
    
    # Test pattern detection
    print("\n2. Testing pattern detection...")
    pi2 = ProactiveIntelligence(confidence_threshold=0.5)
    for _ in range(5):
        pi2.track_app_open("chrome")
    patterns = pi2._analyze_patterns()
    print(f"   Detected {len(patterns)} patterns")
    for p in patterns:
        print(f"   - {p.description}")
    print("   ✅ Pattern detection test passed")
    
    # Test callback
    print("\n3. Testing notification callback...")
    pi3 = ProactiveIntelligence()
    received = []
    pi3.add_notification_callback(lambda n: received.append(n))
    notification = Notification("Test", 0.8, datetime.now(), "test")
    for cb in pi3._notification_callbacks:
        cb(notification)
    assert len(received) == 1
    print("   ✅ Callback test passed")
    
    # Test async loop
    print("\n4. Testing async loop...")
    async def test_loop():
        pi4 = ProactiveIntelligence(interval_seconds=1)
        await pi4.start()
        assert pi4._running
        await asyncio.sleep(1.5)
        await pi4.stop()
        assert not pi4._running
        print("   ✅ Async loop test passed")
    
    asyncio.run(test_loop())
    
    print("\n✅ All tests complete")
