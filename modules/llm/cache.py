"""
LLM Memory Cache - JARVIS v4.0 Refactor
Response caching to reduce Ollama calls
"""

import hashlib
import json
import sys
from pathlib import Path
from typing import Dict, Optional, Any
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class LLMMemoryCache:
    """
    In-memory cache for LLM responses
    """
    
    def __init__(self, ttl: int = 3600):
        """
        Initialize cache
        
        Args:
            ttl: Time to live in seconds
        """
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._ttl = ttl
    
    def _generate_key(self, prompt: str, context: str = "") -> str:
        """
        Generate cache key from prompt and context
        
        Args:
            prompt: User prompt
            context: Additional context
            
        Returns:
            Cache key
        """
        data = f"{prompt}|{context}"
        return hashlib.md5(data.encode()).hexdigest()
    
    def get(self, prompt: str, context: str = "") -> Optional[str]:
        """
        Get cached response
        
        Args:
            prompt: User prompt
            context: Additional context
            
        Returns:
            Cached response or None
        """
        key = self._generate_key(prompt, context)
        
        if key in self._cache:
            entry = self._cache[key]
            
            # Check if expired
            if datetime.now() < entry["expires"]:
                return entry["response"]
            else:
                # Remove expired entry
                del self._cache[key]
        
        return None
    
    def set(self, prompt: str, response: str, context: str = "") -> None:
        """
        Cache response
        
        Args:
            prompt: User prompt
            response: LLM response
            context: Additional context
        """
        key = self._generate_key(prompt, context)
        
        self._cache[key] = {
            "response": response,
            "expires": datetime.now() + timedelta(seconds=self._ttl),
            "timestamp": datetime.now()
        }
    
    def clear(self) -> None:
        """Clear all cache entries"""
        self._cache.clear()
    
    def cleanup_expired(self) -> int:
        """
        Remove expired entries
        
        Returns:
            Number of entries removed
        """
        now = datetime.now()
        expired_keys = [
            key for key, entry in self._cache.items()
            if now >= entry["expires"]
        ]
        
        for key in expired_keys:
            del self._cache[key]
        
        return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Cache stats
        """
        total_entries = len(self._cache)
        expired_count = sum(
            1 for entry in self._cache.values()
            if datetime.now() >= entry["expires"]
        )
        
        return {
            "total_entries": total_entries,
            "expired_entries": expired_count,
            "active_entries": total_entries - expired_count,
            "ttl": self._ttl
        }
