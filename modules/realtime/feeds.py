"""
Real-time Intelligence Module
v4.0 - RSS feeds, NewsAPI, Weather
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class FeedType(Enum):
    """Feed types"""
    RSS = "rss"
    NEWS = "news"
    WEATHER = "weather"


@dataclass
class FeedItem:
    """Feed item"""
    title: str
    description: str
    link: str
    published: datetime
    source: str
    feed_type: FeedType


class RealtimeFeeds:
    """
    Real-time intelligence feeds
    
    Fetches and processes RSS feeds, NewsAPI, and weather data
    """
    
    def __init__(self, news_api_key: Optional[str] = None, weather_api_key: Optional[str] = None):
        """
        Initialize realtime feeds
        
        Args:
            news_api_key: NewsAPI key (free tier: 100 requests/day)
            weather_api_key: OpenWeatherMap API key (free tier)
        """
        self.news_api_key = news_api_key
        self.weather_api_key = weather_api_key
        
        # RSS feed URLs
        self._rss_feeds = [
            "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
            "https://feeds.bbci.co.uk/news/technology/rss.xml",
            "https://www.theverge.com/rss/index.xml"
        ]
        
        # Cache
        self._cache: Dict[str, List[FeedItem]] = {}
        self._cache_expiry: Dict[str, datetime] = {}
        self._cache_duration = timedelta(minutes=30)
        
        logger.info("Real-time Feeds initialized")
    
    async def fetch_rss(self, url: str) -> List[FeedItem]:
        """
        Fetch RSS feed
        
        Args:
            url: RSS feed URL
            
        Returns:
            List of feed items
        """
        try:
            import aiohttp
            import feedparser
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10.0)) as response:
                    response.raise_for_status()
                    content = await response.text()
                    
                    # Parse RSS
                    feed = feedparser.parse(content)
                    
                    items = []
                    for entry in feed.entries[:10]:  # Limit to 10 items
                        # Handle different timestamp formats
                        published_parsed = entry.get('published_parsed')
                        if published_parsed:
                            if isinstance(published_parsed, tuple):
                                published = datetime.fromtimestamp(
                                    __import__('time').mktime(published_parsed)
                                )
                            else:
                                published = datetime.fromtimestamp(published_parsed)
                        else:
                            published = datetime.now()
                        
                        items.append(FeedItem(
                            title=entry.get('title', ''),
                            description=entry.get('description', ''),
                            link=entry.get('link', ''),
                            published=published,
                            source=url,
                            feed_type=FeedType.RSS
                        ))
                    
                    logger.info(f"Fetched {len(items)} items from RSS: {url}")
                    return items
                    
        except ImportError:
            logger.warning("feedparser not installed, skipping RSS")
            return []
        except Exception as e:
            logger.error(f"Error fetching RSS {url}: {e}")
            return []
    
    async def fetch_news(self, query: str = "AI", limit: int = 5) -> List[FeedItem]:
        """
        Fetch news from NewsAPI
        
        Args:
            query: Search query
            limit: Number of articles
            
        Returns:
            List of feed items
        """
        if not self.news_api_key:
            logger.warning("NewsAPI key not provided")
            return []
        
        try:
            import aiohttp
            
            url = f"https://newsapi.org/v2/everything"
            params = {
                "q": query,
                "apiKey": self.news_api_key,
                "pageSize": limit,
                "sortBy": "publishedAt"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10.0)) as response:
                    response.raise_for_status()
                    data = await response.json()
                    
                    if data.get("status") != "ok":
                        logger.error(f"NewsAPI error: {data.get('message')}")
                        return []
                    
                    items = []
                    for article in data.get("articles", []):
                        published = datetime.fromisoformat(
                            article.get("publishedAt", "").replace("Z", "+00:00")
                        ) if article.get("publishedAt") else datetime.now()
                        
                        items.append(FeedItem(
                            title=article.get("title", ""),
                            description=article.get("description", ""),
                            link=article.get("url", ""),
                            published=published,
                            source="NewsAPI",
                            feed_type=FeedType.NEWS
                        ))
                    
                    logger.info(f"Fetched {len(items)} news articles")
                    return items
                    
        except Exception as e:
            logger.error(f"Error fetching news: {e}")
            return []
    
    async def fetch_weather(self, city: str = "London") -> Optional[Dict[str, Any]]:
        """
        Fetch weather from OpenWeatherMap
        
        Args:
            city: City name
            
        Returns:
            Weather data dict
        """
        if not self.weather_api_key:
            logger.warning("Weather API key not provided")
            return None
        
        try:
            import aiohttp
            
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": city,
                "appid": self.weather_api_key,
                "units": "metric"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10.0)) as response:
                    response.raise_for_status()
                    data = await response.json()
                    
                    if data.get("cod") != 200:
                        logger.error(f"Weather API error: {data.get('message')}")
                        return None
                    
                    weather = {
                        "city": data.get("name", city),
                        "temperature": data.get("main", {}).get("temp", 0),
                        "description": data.get("weather", [{}])[0].get("description", ""),
                        "humidity": data.get("main", {}).get("humidity", 0),
                        "wind_speed": data.get("wind", {}).get("speed", 0),
                        "timestamp": datetime.now()
                    }
                    
                    logger.info(f"Fetched weather for {city}")
                    return weather
                    
        except Exception as e:
            logger.error(f"Error fetching weather: {e}")
            return None
    
    async def get_all_feeds(self) -> List[FeedItem]:
        """
        Get all feed items (RSS + News)
        
        Returns:
            Combined list of feed items
        """
        all_items = []
        
        # Fetch RSS feeds
        for url in self._rss_feeds:
            items = await self.fetch_rss(url)
            all_items.extend(items)
        
        # Fetch news
        news_items = await self.fetch_news()
        all_items.extend(news_items)
        
        # Sort by published date
        all_items.sort(key=lambda x: x.published, reverse=True)
        
        return all_items[:20]  # Return top 20
    
    async def summarize_feeds(self, items: List[FeedItem]) -> str:
        """
        Summarize feed items using Ollama
        
        Args:
            items: Feed items to summarize
            
        Returns:
            Summary text
        """
        try:
            from brain.ollama_client import chat
            
            if not items:
                return "No recent news available."
            
            # Build summary prompt
            headlines = "\n".join([f"- {item.title}" for item in items[:10]])
            
            prompt = f"""Summarize these recent headlines in 2-3 sentences:
{headlines}

Focus on key trends and important information."""
            
            summary = await asyncio.to_thread(chat, prompt, [])
            return summary
            
        except Exception as e:
            logger.error(f"Error summarizing feeds: {e}")
            return f"Latest headlines: {', '.join([item.title for item in items[:3]])}"
    
    def _is_cache_valid(self, key: str) -> bool:
        """Check if cache is still valid"""
        if key not in self._cache_expiry:
            return False
        return datetime.now() < self._cache_expiry[key]
    
    async def get_cached_or_fetch(self, key: str, fetch_func) -> List[FeedItem]:
        """
        Get from cache or fetch fresh data
        
        Args:
            key: Cache key
            fetch_func: Async function to fetch data
            
        Returns:
            Feed items
        """
        if self._is_cache_valid(key):
            return self._cache[key]
        
        items = await fetch_func()
        self._cache[key] = items
        self._cache_expiry[key] = datetime.now() + self._cache_duration
        
        return items


# Singleton instance
_realtime_feeds: Optional[RealtimeFeeds] = None


def get_realtime_feeds() -> RealtimeFeeds:
    """Get or create singleton instance"""
    global _realtime_feeds
    if _realtime_feeds is None:
        try:
            from config import NEWS_API_KEY, WEATHER_API_KEY
            _realtime_feeds = RealtimeFeeds(
                news_api_key=NEWS_API_KEY,
                weather_api_key=WEATHER_API_KEY
            )
        except ImportError:
            _realtime_feeds = RealtimeFeeds()
    return _realtime_feeds


async def test() -> None:
    """Test realtime feeds"""
    print("Testing Real-time Feeds...")
    
    feeds = RealtimeFeeds()
    
    # Test RSS
    print("\n1. Testing RSS feeds...")
    rss_items = await feeds.fetch_rss("https://feeds.bbci.co.uk/news/technology/rss.xml")
    print(f"   Fetched {len(rss_items)} RSS items")
    if rss_items:
        print(f"   Latest: {rss_items[0].title}")
    
    # Test news (will fail without API key)
    print("\n2. Testing NewsAPI...")
    news_items = await feeds.fetch_news()
    print(f"   Fetched {len(news_items)} news items")
    
    # Test weather (will fail without API key)
    print("\n3. Testing Weather API...")
    weather = await feeds.fetch_weather()
    if weather:
        print(f"   Weather: {weather}")
    else:
        print("   Weather API key not provided")
    
    # Test summary
    print("\n4. Testing summarization...")
    all_items = rss_items + news_items
    if all_items:
        summary = await feeds.summarize_feeds(all_items)
        print(f"   Summary: {summary[:200]}...")
    
    print("\n✅ Real-time Feeds test complete")


if __name__ == "__main__":
    asyncio.run(test())
