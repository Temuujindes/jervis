"""
Memory System Module
Handles persistent storage of user data, preferences, and conversation history
v4.0 - Smart memory layers
"""

# Legacy memory manager (may have config dependencies)
# from .memory_manager import MemoryManager

from .layers import SmartMemoryLayers, MemoryType, MemoryItem
from .system import MemorySystem

__all__ = ['SmartMemoryLayers', 'MemoryType', 'MemoryItem', 'MemorySystem']
