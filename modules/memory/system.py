"""
Memory System - JARVIS v4.0 Refactor
Identity/Episodic/Skill/Goal memory with scoring and decay
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class MemoryType(Enum):
    """Memory layer types"""
    IDENTITY = "identity"
    EPISODIC = "episodic"
    SKILL = "skill"
    GOAL = "goal"


@dataclass
class MemoryItem:
    """Memory item with scoring"""
    id: str
    content: str
    memory_type: MemoryType
    timestamp: datetime
    importance: float  # 0.0 to 1.0
    access_count: int
    last_accessed: Optional[datetime]
    tags: List[str]
    
    def calculate_score(self) -> float:
        """
        Calculate memory score (importance × recency × frequency)
        
        Returns:
            Score between 0.0 and 1.0
        """
        # Base importance
        score = self.importance
        
        # Recency factor (more recent = higher score)
        if self.last_accessed:
            days_since_access = (datetime.now() - self.last_accessed).days
            recency_factor = max(0.1, 1.0 - (days_since_access / 30))
            score *= recency_factor
        
        # Frequency factor (more access = higher score)
        frequency_factor = min(1.0, 1.0 + (self.access_count * 0.1))
        score *= frequency_factor
        
        return min(1.0, score)


class MemorySystem:
    """
    Unified memory system with scoring and decay
    """
    
    def __init__(self, config):
        """
        Initialize memory system
        
        Args:
            config: Memory configuration
        """
        self.config = config
        self._memories: Dict[MemoryType, List[MemoryItem]] = {
            mem_type: [] for mem_type in MemoryType
        }
        self._storage_file = Path(config.db_path)
        self._loaded = False
        logger.info("Memory system initialized")
    
    async def initialize(self) -> None:
        """Load memories from storage"""
        if self._loaded:
            return
        
        try:
            if self._storage_file.exists():
                with open(self._storage_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    
                    for mem_type in MemoryType:
                        for item_data in data.get(mem_type.value, []):
                            item = MemoryItem(
                                id=item_data["id"],
                                content=item_data["content"],
                                memory_type=MemoryType(item_data["memory_type"]),
                                timestamp=datetime.fromisoformat(item_data["timestamp"]),
                                importance=item_data["importance"],
                                access_count=item_data["access_count"],
                                last_accessed=datetime.fromisoformat(item_data["last_accessed"]) if item_data.get("last_accessed") else None,
                                tags=item_data.get("tags", [])
                            )
                            self._memories[mem_type].append(item)
            
            self._loaded = True
            logger.info(f"Loaded {sum(len(v) for v in self._memories.values())} memories")
        
        except Exception as e:
            logger.error(f"Error loading memories: {e}")
    
    async def add(
        self,
        content: str,
        memory_type: MemoryType,
        importance: float = 0.5,
        tags: List[str] = None
    ) -> str:
        """
        Add memory
        
        Args:
            content: Memory content
            memory_type: Memory type
            importance: Importance score (0.0 to 1.0)
            tags: Optional tags
            
        Returns:
            Memory ID
        """
        memory_id = f"{memory_type.value}_{datetime.now().timestamp()}"
        
        item = MemoryItem(
            id=memory_id,
            content=content,
            memory_type=memory_type,
            timestamp=datetime.now(),
            importance=importance,
            access_count=0,
            last_accessed=None,
            tags=tags or []
        )
        
        self._memories[memory_type].append(item)
        await self._save()
        
        logger.debug(f"Added {memory_type.value} memory: {content[:50]}...")
        return memory_id
    
    async def recall(self, memory_id: str) -> Optional[MemoryItem]:
        """
        Recall memory by ID
        
        Args:
            memory_id: Memory ID
            
        Returns:
            Memory item or None
        """
        for mem_type, items in self._memories.items():
            for item in items:
                if item.id == memory_id:
                    # Update access stats
                    item.access_count += 1
                    item.last_accessed = datetime.now()
                    await self._save()
                    return item
        
        return None
    
    async def search(
        self,
        query: str,
        memory_type: Optional[MemoryType] = None,
        limit: int = 5
    ) -> List[MemoryItem]:
        """
        Search memories
        
        Args:
            query: Search query
            memory_type: Specific memory type (None = all)
            limit: Max results
            
        Returns:
            List of matching memories
        """
        query_lower = query.lower()
        results = []
        
        types_to_search = [memory_type] if memory_type else list(MemoryType)
        
        for mem_type in types_to_search:
            for item in self._memories[mem_type]:
                if query_lower in item.content.lower():
                    results.append(item)
        
        # Sort by score
        results.sort(key=lambda x: x.calculate_score(), reverse=True)
        
        return results[:limit]
    
    async def decay_old_memories(self) -> int:
        """
        Remove old/low-value memories
        
        Returns:
            Number of memories removed
        """
        removed = 0
        cutoff_date = datetime.now() - timedelta(days=self.config.memory_decay_days)
        
        for mem_type in MemoryType:
            to_remove = []
            for item in self._memories[mem_type]:
                # Remove if too old and low score
                if item.timestamp < cutoff_date and item.calculate_score() < self.config.min_score:
                    to_remove.append(item)
            
            for item in to_remove:
                self._memories[mem_type].remove(item)
                removed += 1
        
        if removed > 0:
            await self._save()
            logger.info(f"Decayed {removed} old memories")
        
        return removed
    
    async def get_identity_context(self) -> Dict[str, Any]:
        """Get identity context"""
        identity_memories = await self.search("", MemoryType.IDENTITY, limit=10)
        
        context = {}
        for mem in identity_memories:
            if "name" in mem.tags:
                context["name"] = mem.content
            elif "preference" in mem.tags:
                context.setdefault("preferences", []).append(mem.content)
        
        return context
    
    async def search_episodic(self, query: str, limit: int = 5) -> List[str]:
        """Search episodic memories"""
        results = await self.search(query, MemoryType.EPISODIC, limit)
        return [item.content for item in results]
    
    async def search_skills(self, query: str, limit: int = 5) -> List[str]:
        """Search skill memories"""
        results = await self.search(query, MemoryType.SKILL, limit)
        return [item.content for item in results]
    
    async def get_active_goals(self, limit: int = 5) -> List[str]:
        """Get active goals"""
        results = self._memories[MemoryType.GOAL]
        results.sort(key=lambda x: x.calculate_score(), reverse=True)
        return [item.content for item in results[:limit]]
    
    async def _save(self) -> None:
        """Save memories to storage"""
        try:
            data = {}
            for mem_type, items in self._memories.items():
                data[mem_type.value] = [asdict(item) for item in items]
            
            # Convert datetime to ISO
            for mem_type in data:
                for item in data[mem_type]:
                    item["timestamp"] = item["timestamp"].isoformat()
                    if item.get("last_accessed"):
                        item["last_accessed"] = item["last_accessed"].isoformat()
            
            self._storage_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self._storage_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        
        except Exception as e:
            logger.error(f"Error saving memories: {e}")
    
    async def shutdown(self) -> None:
        """Shutdown memory system"""
        await self._save()
        logger.info("Memory system shutdown")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory statistics"""
        return {
            "total": sum(len(items) for items in self._memories.values()),
            "by_type": {
                mem_type.value: len(items)
                for mem_type, items in self._memories.items()
            },
            "decay_days": self.config.memory_decay_days,
            "min_score": self.config.min_score
        }
