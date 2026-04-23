"""
Proactive Intelligence Module
v4.0 - Background pattern detection and proactive notifications
Uses APScheduler for periodic analysis
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from collections import defaultdict, deque

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


@dataclass
class Pattern:
    """Detected user pattern"""
    pattern_type: str  # "time", "app", "search", "action"
    description: str
    confidence: float
    frequency: int
    last_seen: datetime
    data: Dict = field(default_factory=dict)


@dataclass
class Notification:
    """Proactive notification"""
    message: str
    confidence: float
    timestamp: datetime
    pattern_type: str


class ProactiveIntelligence:
    """
    Proactive intelligence system
    
    Tracks user behavior patterns and proactively suggests actions
    Runs in background using APScheduler
    """
    
    def __init__(self, interval_seconds: int = 60, confidence_threshold: float = 0.8):
        """
        Initialize proactive intelligence
        
        Args:
            interval_seconds: Analysis interval in seconds
            confidence_threshold: Minimum confidence to trigger notification
        """
        self.interval_seconds = interval_seconds
        self.confidence_threshold = confidence_threshold
        
        # Pattern tracking
        self._app_usage: Dict[str, List[datetime]] = defaultdict(list)
        self._search_history: deque = deque(maxlen=100)
        self._action_history: deque = deque(maxlen=100)
        self._time_patterns: Dict[str, List[datetime]] = defaultdict(list)
        
        # Detected patterns
        self._patterns: List[Pattern] = []
        
        # Notification callbacks
        self._notification_callbacks: List[Callable] = []
        
        # Running state
        self._running = False
        self._scheduler_task: Optional[asyncio.Task] = None
        
        logger.info("Proactive Intelligence initialized")
    
    def track_app_open(self, app_name: str) -> None:
        """
        Track application opening
        
        Args:
            app_name: Name of application
        """
        now = datetime.now()
        self._app_usage[app_name].append(now)
        self._action_history.append(("open_app", app_name, now))
        logger.debug(f"Tracked app open: {app_name}")
    
    def track_search(self, query: str) -> None:
        """
        Track web search
        
        Args:
            query: Search query
        """
        now = datetime.now()
        self._search_history.append((query, now))
        self._action_history.append(("search", query, now))
        logger.debug(f"Tracked search: {query}")
    
    def track_action(self, action: str, details: str = "") -> None:
        """
        Track generic action
        
        Args:
            action: Action type
            details: Action details
        """
        now = datetime.now()
        self._action_history.append((action, details, now))
        logger.debug(f"Tracked action: {action} - {details}")
    
    def add_notification_callback(self, callback: Callable[[Notification], None]) -> None:
        """
        Add callback for proactive notifications
        
        Args:
            callback: Function to call with notification
        """
        self._notification_callbacks.append(callback)
    
    def _analyze_patterns(self) -> List[Pattern]:
        """
        Analyze tracked data for patterns
        
        Returns:
            List of detected patterns
        """
        patterns = []
        now = datetime.now()
        
        # Analyze app usage patterns
        for app, times in self._app_usage.items():
            if len(times) >= 3:  # Need at least 3 occurrences
                # Check for time patterns
                hours = [t.hour for t in times]
                hour_counts = defaultdict(int)
                for h in hours:
                    hour_counts[h] += 1
                
                # Find most common hour
                if hour_counts:
                    common_hour, count = max(hour_counts.items(), key=lambda x: x[1])
                    confidence = count / len(times)
                    
                    if confidence >= self.confidence_threshold:
                        patterns.append(Pattern(
                            pattern_type="time",
                            description=f"You open {app} around {common_hour}:00",
                            confidence=confidence,
                            frequency=count,
                            last_seen=times[-1],
                            data={"app": app, "hour": common_hour}
                        ))
        
        # Analyze search patterns
        if len(self._search_history) >= 5:
            # Check for repeated searches
            search_terms = [s[0].lower() for s in self._search_history]
            term_counts = defaultdict(int)
            for term in search_terms:
                term_counts[term] += 1
            
            for term, count in term_counts.items():
                if count >= 2:
                    confidence = count / len(search_terms)
                    if confidence >= self.confidence_threshold:
                        patterns.append(Pattern(
                            pattern_type="search",
                            description=f"You frequently search for '{term}'",
                            confidence=confidence,
                            frequency=count,
                            last_seen=self._search_history[-1][1],
                            data={"query": term}
                        ))
        
        self._patterns = patterns
        return patterns
    
    def _generate_notifications(self, patterns: List[Pattern]) -> List[Notification]:
        """
        Generate proactive notifications from patterns
        
        Args:
            patterns: Detected patterns
            
        Returns:
            List of notifications
        """
        notifications = []
        now = datetime.now()
        
        for pattern in patterns:
            # Time-based notifications
            if pattern.pattern_type == "time":
                hour = pattern.data.get("hour", 0)
                if now.hour == hour:
                    app = pattern.data.get("app", "")
                    notifications.append(Notification(
                        message=f"You usually open {app} at this time. Would you like me to open it?",
                        confidence=pattern.confidence,
                        timestamp=now,
                        pattern_type="time"
                    ))
            
            # Search-based notifications
            elif pattern.pattern_type == "search":
                query = pattern.data.get("query", "")
                notifications.append(Notification(
                    message=f"You've searched for '{query}' multiple times. Should I save this as a favorite?",
                    confidence=pattern.confidence,
                    timestamp=now,
                    pattern_type="search"
                ))
        
        return notifications
    
    async def _analysis_loop(self) -> None:
        """
        Background analysis loop
        """
        logger.info("Starting proactive intelligence analysis loop")
        
        while self._running:
            try:
                # Analyze patterns
                patterns = self._analyze_patterns()
                
                # Generate notifications
                notifications = self._generate_notifications(patterns)
                
                # Send notifications
                for notification in notifications:
                    logger.info(f"Proactive notification: {notification.message}")
                    for callback in self._notification_callbacks:
                        try:
                            if asyncio.iscoroutinefunction(callback):
                                await callback(notification)
                            else:
                                callback(notification)
                        except Exception as e:
                            logger.error(f"Error in notification callback: {e}")
                
                # Wait for next interval
                await asyncio.sleep(self.interval_seconds)
                
            except Exception as e:
                logger.error(f"Error in analysis loop: {e}")
                await asyncio.sleep(self.interval_seconds)
        
        logger.info("Proactive intelligence analysis loop stopped")
    
    async def start(self) -> None:
        """Start proactive intelligence background loop"""
        if self._running:
            logger.warning("Proactive intelligence already running")
            return
        
        self._running = True
        self._scheduler_task = asyncio.create_task(self._analysis_loop())
        logger.info("Proactive intelligence started")
    
    async def stop(self) -> None:
        """Stop proactive intelligence background loop"""
        if not self._running:
            return
        
        self._running = False
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass
        
        logger.info("Proactive intelligence stopped")
    
    def get_patterns(self) -> List[Pattern]:
        """Get detected patterns"""
        return self._patterns.copy()
    
    def get_stats(self) -> Dict:
        """Get statistics"""
        return {
            "app_usage_count": sum(len(times) for times in self._app_usage.values()),
            "search_history_count": len(self._search_history),
            "action_history_count": len(self._action_history),
            "patterns_detected": len(self._patterns),
            "running": self._running
        }


# Singleton instance
_proactive_intelligence: Optional[ProactiveIntelligence] = None


def get_proactive_intelligence() -> ProactiveIntelligence:
    """Get or create singleton instance"""
    global _proactive_intelligence
    if _proactive_intelligence is None:
        _proactive_intelligence = ProactiveIntelligence()
    return _proactive_intelligence


async def test() -> None:
    """Test proactive intelligence"""
    print("Testing Proactive Intelligence...")
    
    pi = ProactiveIntelligence(interval_seconds=2, confidence_threshold=0.5)
    
    # Simulate user behavior
    print("\n1. Simulating user behavior...")
    for i in range(5):
        pi.track_app_open("chrome")
        await asyncio.sleep(0.1)
    
    pi.track_search("Python tutorial")
    pi.track_search("Python tutorial")
    await asyncio.sleep(0.1)
    
    # Analyze patterns
    print("2. Analyzing patterns...")
    patterns = pi._analyze_patterns()
    print(f"   Detected {len(patterns)} patterns:")
    for p in patterns:
        print(f"   - {p.description} (confidence: {p.confidence:.2f})")
    
    # Generate notifications
    print("3. Generating notifications...")
    notifications = pi._generate_notifications(patterns)
    print(f"   Generated {len(notifications)} notifications:")
    for n in notifications:
        print(f"   - {n.message}")
    
    # Test callback
    print("4. Testing notification callback...")
    received = []
    
    def callback(notification: Notification):
        received.append(notification)
        print(f"   Received: {notification.message}")
    
    pi.add_notification_callback(callback)
    
    # Manually trigger analysis
    patterns = pi._analyze_patterns()
    notifications = pi._generate_notifications(patterns)
    for n in notifications:
        callback(n)
    
    print(f"   Total received: {len(received)}")
    
    # Get stats
    print("5. Statistics:")
    stats = pi.get_stats()
    for k, v in stats.items():
        print(f"   {k}: {v}")
    
    print("\n✅ Proactive Intelligence test complete")


if __name__ == "__main__":
    asyncio.run(test())
