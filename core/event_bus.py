"""
Event Bus - Publish/Subscribe System
v4.0 Refactor - Decoupled module communication
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, List, Callable, Any, Optional
from dataclasses import dataclass
from enum import Enum
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

logger = logging.getLogger(__name__)


class EventType(Enum):
    """Event types"""
    # System events
    SYSTEM_STARTUP = "system_startup"
    SYSTEM_SHUTDOWN = "system_shutdown"
    
    # Input events
    INPUT_RECEIVED = "input_received"
    INPUT_PARSED = "input_parsed"
    
    # Context events
    CONTEXT_BUILT = "context_built"
    
    # Planning events
    PLAN_CREATED = "plan_created"
    PLAN_EXECUTED = "plan_executed"
    PLAN_FAILED = "plan_failed"
    
    # Memory events
    MEMORY_RECALL = "memory_recall"
    MEMORY_STORE = "memory_store"
    
    # Execution events
    ACTION_START = "action_start"
    ACTION_COMPLETE = "action_complete"
    ACTION_FAILED = "action_failed"
    
    # Response events
    RESPONSE_READY = "response_ready"
    RESPONSE_SENT = "response_sent"
    
    # Error events
    ERROR_OCCURRED = "error_occurred"


@dataclass
class Event:
    """Event data"""
    event_type: EventType
    data: Dict[str, Any]
    timestamp: datetime
    source: str
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class EventBus:
    """
    Event bus for decoupled module communication
    
    Implements publish/subscribe pattern
    """
    
    def __init__(self):
        """Initialize event bus"""
        self._subscribers: Dict[EventType, List[Callable]] = {}
        self._event_history: List[Event] = []
        self._max_history = 1000
        logger.info("Event bus initialized")
    
    def subscribe(self, event_type: EventType, callback: Callable) -> None:
        """
        Subscribe to an event type
        
        Args:
            event_type: Event type to subscribe to
            callback: Callback function
        """
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        
        self._subscribers[event_type].append(callback)
        logger.debug(f"Subscribed to {event_type.value}")
    
    def unsubscribe(self, event_type: EventType, callback: Callable) -> None:
        """
        Unsubscribe from an event type
        
        Args:
            event_type: Event type to unsubscribe from
            callback: Callback function
        """
        if event_type in self._subscribers:
            if callback in self._subscribers[event_type]:
                self._subscribers[event_type].remove(callback)
                logger.debug(f"Unsubscribed from {event_type.value}")
    
    async def publish(self, event_type: EventType, data: Dict[str, Any], source: str = "system") -> None:
        """
        Publish an event
        
        Args:
            event_type: Event type
            data: Event data
            source: Source of the event
        """
        event = Event(
            event_type=event_type,
            data=data,
            timestamp=datetime.now(),
            source=source
        )
        
        # Add to history
        self._event_history.append(event)
        if len(self._event_history) > self._max_history:
            self._event_history.pop(0)
        
        # Notify subscribers
        if event_type in self._subscribers:
            for callback in self._subscribers[event_type]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(event)
                    else:
                        callback(event)
                except Exception as e:
                    logger.error(f"Error in event callback: {e}")
        
        logger.debug(f"Published event: {event_type.value} from {source}")
    
    def get_history(self, event_type: Optional[EventType] = None, limit: int = 100) -> List[Event]:
        """
        Get event history
        
        Args:
            event_type: Filter by event type (None = all)
            limit: Max events to return
            
        Returns:
            List of events
        """
        events = self._event_history
        
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        
        return events[-limit:]
    
    def clear_history(self) -> None:
        """Clear event history"""
        self._event_history = []
        logger.info("Event history cleared")


# Singleton instance
_event_bus: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """Get or create singleton instance"""
    global _event_bus
    if _event_bus is None:
        _event_bus = EventBus()
    return _event_bus
