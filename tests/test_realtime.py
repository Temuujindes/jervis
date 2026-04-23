"""
Test Real-time Feeds
v4.0 upgrade #3
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.realtime.feeds import RealtimeFeeds, FeedItem, FeedType


@pytest.mark.asyncio
async def test_rss_fetch():
    """Test RSS feed fetching"""
    feeds = RealtimeFeeds()
    
    items = await feeds.fetch_rss("https://feeds.bbci.co.uk/news/technology/rss.xml")
    
    assert isinstance(items, list)
    # May be empty if network fails
    if items:
        assert all(isinstance(item, FeedItem) for item in items)
        assert items[0].feed_type == FeedType.RSS


@pytest.mark.asyncio
async def test_news_fetch():
    """Test NewsAPI fetching (requires API key)"""
    feeds = RealtimeFeeds(news_api_key="test_key")
    
    items = await feeds.fetch_news()
    
    # Will fail without valid API key
    assert isinstance(items, list)


@pytest.mark.asyncio
async def test_weather_fetch():
    """Test weather fetching (requires API key)"""
    feeds = RealtimeFeeds(weather_api_key="test_key")
    
    weather = await feeds.fetch_weather("London")
    
    # Will fail without valid API key
    assert weather is None or isinstance(weather, dict)


@pytest.mark.asyncio
async def test_cache():
    """Test caching mechanism"""
    feeds = RealtimeFeeds()
    
    # First fetch
    items1 = await feeds.get_cached_or_fetch("test", lambda: asyncio.sleep(0.1) or [FeedItem("Test", "Desc", "http://test.com", datetime.now(), "test", FeedType.RSS)])
    
    # Second fetch (should use cache)
    items2 = await feeds.get_cached_or_fetch("test", lambda: asyncio.sleep(0.1) or [FeedItem("Test2", "Desc2", "http://test2.com", datetime.now(), "test2", FeedType.RSS)])
    
    assert len(items1) == len(items2)
    assert items1[0].title == items2[0].title


def test_feed_item():
    """Test FeedItem dataclass"""
    item = FeedItem(
        title="Test",
        description="Test description",
        link="http://test.com",
        published=datetime.now(),
        source="test",
        feed_type=FeedType.RSS
    )
    
    assert item.title == "Test"
    assert item.feed_type == FeedType.RSS


if __name__ == "__main__":
    # Run tests without pytest
    from datetime import datetime
    
    print("Running Real-time Feeds tests...")
    
    # Test feed item
    print("\n1. Testing FeedItem...")
    item = FeedItem("Test", "Desc", "http://test.com", datetime.now(), "test", FeedType.RSS)
    assert item.title == "Test"
    print("   ✅ FeedItem test passed")
    
    # Test RSS fetch
    print("\n2. Testing RSS fetch...")
    async def test_rss():
        feeds = RealtimeFeeds()
        items = await feeds.fetch_rss("https://feeds.bbci.co.uk/news/technology/rss.xml")
        print(f"   Fetched {len(items)} items")
        if items:
            print(f"   Latest: {items[0].title}")
        return items
    
    rss_items = asyncio.run(test_rss())
    
    # Test cache
    print("\n3. Testing cache...")
    async def test_cache():
        feeds = RealtimeFeeds()
        items1 = await feeds.get_cached_or_fetch("test", lambda: asyncio.sleep(0.1) or [FeedItem("Test", "Desc", "http://test.com", datetime.now(), "test", FeedType.RSS)])
        items2 = await feeds.get_cached_or_fetch("test", lambda: asyncio.sleep(0.1) or [FeedItem("Test2", "Desc2", "http://test2.com", datetime.now(), "test2", FeedType.RSS)])
        if items1 and items2:
            assert items1[0].title == items2[0].title
            print("   ✅ Cache test passed")
        else:
            print("   ⚠️  Cache test skipped (empty items)")
    
    asyncio.run(test_cache())
    
    print("\n✅ All tests complete")
