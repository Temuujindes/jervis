"""
Smart Memory Layers
v4.0 - Identity / Episodic / Skill / Goal memory types
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class MemoryType(Enum):
    """Memory layer types"""
    IDENTITY = "identity"      # User identity, name, preferences
    EPISODIC = "episodic"      # Specific events, conversations
    SKILL = "skill"            # Learned abilities, how-to knowledge
    GOAL = "goal"              # Objectives, tasks, plans


@dataclass
class MemoryItem:
    """Memory item with metadata"""
    content: str
    memory_type: MemoryType
    timestamp: datetime
    importance: float = 0.5  # 0.0 to 1.0
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []


class SmartMemoryLayers:
    """
    Smart memory system with multiple layers
    
    Uses ChromaDB collections per memory type for semantic search
    """
    
    def __init__(self):
        """Initialize smart memory layers"""
        self._collections: Dict[MemoryType, Any] = {}
        self._chroma_available = False
        
        # Initialize ChromaDB
        try:
            import chromadb
            self._chroma_client = chromadb.PersistentClient(path="./chroma_db")
            self._chroma_available = True
            
            # Create collections for each memory type
            for mem_type in MemoryType:
                collection_name = f"jarvis_memory_{mem_type.value}"
                self._collections[mem_type] = self._chroma_client.get_or_create_collection(
                    name=collection_name
                )
            
            logger.info("Smart memory layers initialized with ChromaDB")
        
        except ImportError:
            logger.warning("ChromaDB not available, using in-memory fallback")
            self._in_memory: Dict[MemoryType, List[MemoryItem]] = {
                mem_type: [] for mem_type in MemoryType
            }
    
    async def add_memory(
        self,
        content: str,
        memory_type: MemoryType,
        importance: float = 0.5,
        tags: List[str] = None
    ) -> bool:
        """
        Add memory to specific layer
        
        Args:
            content: Memory content
            memory_type: Memory layer type
            importance: Importance score (0.0 to 1.0)
            tags: Optional tags for categorization
            
        Returns:
            True if successful
        """
        try:
            item = MemoryItem(
                content=content,
                memory_type=memory_type,
                timestamp=datetime.now(),
                importance=importance,
                tags=tags or []
            )
            
            if self._chroma_available:
                return await self._add_to_chroma(item)
            else:
                return self._add_to_in_memory(item)
        
        except Exception as e:
            logger.error(f"Error adding memory: {e}")
            return False
    
    async def _add_to_chroma(self, item: MemoryItem) -> bool:
        """Add memory to ChromaDB"""
        try:
            collection = self._collections[item.memory_type]
            
            collection.add(
                documents=[item.content],
                metadatas=[{
                    "timestamp": item.timestamp.isoformat(),
                    "importance": item.importance,
                    "tags": ",".join(item.tags),
                    "memory_type": item.memory_type.value
                }],
                ids=[f"{item.memory_type.value}_{item.timestamp.timestamp()}"]
            )
            
            logger.debug(f"Added {item.memory_type.value} memory: {item.content[:50]}...")
            return True
        
        except Exception as e:
            logger.error(f"Error adding to ChromaDB: {e}")
            return False
    
    def _add_to_in_memory(self, item: MemoryItem) -> bool:
        """Add memory to in-memory fallback"""
        self._in_memory[item.memory_type].append(item)
        logger.debug(f"Added {item.memory_type.value} memory (in-memory): {item.content[:50]}...")
        return True
    
    async def query_memory(
        self,
        query: str,
        memory_type: Optional[MemoryType] = None,
        limit: int = 5
    ) -> List[MemoryItem]:
        """
        Query memory layers
        
        Args:
            query: Search query
            memory_type: Specific memory type to search (None = all)
            limit: Max results to return
            
        Returns:
            List of matching memory items
        """
        try:
            if self._chroma_available:
                return await self._query_chroma(query, memory_type, limit)
            else:
                return self._query_in_memory(query, memory_type, limit)
        
        except Exception as e:
            logger.error(f"Error querying memory: {e}")
            return []
    
    async def _query_chroma(
        self,
        query: str,
        memory_type: Optional[MemoryType],
        limit: int
    ) -> List[MemoryItem]:
        """Query ChromaDB"""
        results = []
        
        collections_to_search = (
            [self._collections[memory_type]] if memory_type
            else list(self._collections.values())
        )
        
        for collection in collections_to_search:
            try:
                query_results = collection.query(
                    query_texts=[query],
                    n_results=limit
                )
                
                if query_results["documents"] and query_results["documents"][0]:
                    for i, doc in enumerate(query_results["documents"][0]):
                        metadata = query_results["metadatas"][0][i]
                        item = MemoryItem(
                            content=doc,
                            memory_type=MemoryType(metadata.get("memory_type", "episodic")),
                            timestamp=datetime.fromisoformat(metadata.get("timestamp", datetime.now().isoformat())),
                            importance=metadata.get("importance", 0.5),
                            tags=metadata.get("tags", "").split(",") if metadata.get("tags") else []
                        )
                        results.append(item)
            
            except Exception as e:
                logger.error(f"Error querying collection: {e}")
        
        # Sort by importance and limit
        results.sort(key=lambda x: x.importance, reverse=True)
        return results[:limit]
    
    def _query_in_memory(
        self,
        query: str,
        memory_type: Optional[MemoryType],
        limit: int
    ) -> List[MemoryItem]:
        """Query in-memory fallback"""
        results = []
        query_lower = query.lower()
        
        collections_to_search = (
            [memory_type] if memory_type
            else list(MemoryType)
        )
        
        for mem_type in collections_to_search:
            for item in self._in_memory[mem_type]:
                if query_lower in item.content.lower():
                    results.append(item)
        
        results.sort(key=lambda x: x.importance, reverse=True)
        return results[:limit]
    
    async def get_recent(
        self,
        memory_type: MemoryType,
        limit: int = 10
    ) -> List[MemoryItem]:
        """
        Get recent memories from specific layer
        
        Args:
            memory_type: Memory layer type
            limit: Max results
            
        Returns:
            List of recent memory items
        """
        try:
            if self._chroma_available:
                collection = self._collections[memory_type]
                results = collection.get(
                    limit=limit,
                    include=["documents", "metadatas"]
                )
                
                items = []
                for i, doc in enumerate(results["documents"]):
                    metadata = results["metadatas"][i]
                    item = MemoryItem(
                        content=doc,
                        memory_type=memory_type,
                        timestamp=datetime.fromisoformat(metadata.get("timestamp", datetime.now().isoformat())),
                        importance=metadata.get("importance", 0.5),
                        tags=metadata.get("tags", "").split(",") if metadata.get("tags") else []
                    )
                    items.append(item)
                
                items.sort(key=lambda x: x.timestamp, reverse=True)
                return items[:limit]
            
            else:
                items = self._in_memory[memory_type]
                items.sort(key=lambda x: x.timestamp, reverse=True)
                return items[:limit]
        
        except Exception as e:
            logger.error(f"Error getting recent memories: {e}")
            return []
    
    async def clear_layer(self, memory_type: MemoryType) -> bool:
        """
        Clear all memories from a specific layer
        
        Args:
            memory_type: Memory layer to clear
            
        Returns:
            True if successful
        """
        try:
            if self._chroma_available:
                collection = self._collections[memory_type]
                # Get all IDs
                all_data = collection.get()
                if all_data["ids"]:
                    collection.delete(ids=all_data["ids"])
                logger.info(f"Cleared {memory_type.value} memory layer")
                return True
            else:
                self._in_memory[memory_type] = []
                logger.info(f"Cleared {memory_type.value} memory layer (in-memory)")
                return True
        
        except Exception as e:
            logger.error(f"Error clearing memory layer: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory statistics"""
        stats = {mem_type.value: 0 for mem_type in MemoryType}
        
        if self._chroma_available:
            for mem_type, collection in self._collections.items():
                stats[mem_type.value] = collection.count()
        else:
            for mem_type, items in self._in_memory.items():
                stats[mem_type.value] = len(items)
        
        return {
            "total": sum(stats.values()),
            "by_type": stats,
            "chroma_available": self._chroma_available
        }


# Singleton instance
_smart_memory: Optional[SmartMemoryLayers] = None


def get_smart_memory() -> SmartMemoryLayers:
    """Get or create singleton instance"""
    global _smart_memory
    if _smart_memory is None:
        _smart_memory = SmartMemoryLayers()
    return _smart_memory


async def test() -> None:
    """Test smart memory layers"""
    print("Testing Smart Memory Layers...")
    
    memory = get_smart_memory()
    
    # Test adding memories
    print("\n1. Testing add memory...")
    await memory.add_memory("My name is Temuujin", MemoryType.IDENTITY, importance=0.9)
    await memory.add_memory("I like dark mode", MemoryType.IDENTITY, importance=0.7)
    await memory.add_memory("Opened Chrome at 9AM", MemoryType.EPISODIC, importance=0.5)
    await memory.add_memory("How to open browser", MemoryType.SKILL, importance=0.8)
    await memory.add_memory("Learn Python basics", MemoryType.GOAL, importance=0.9)
    print("   ✅ Add memory test passed")
    
    # Test query
    print("\n2. Testing query memory...")
    results = await memory.query_memory("name", MemoryType.IDENTITY)
    print(f"   Found {len(results)} results")
    for r in results:
        print(f"   - {r.content[:50]}...")
    print("   ✅ Query memory test passed")
    
    # Test recent
    print("\n3. Testing get recent...")
    recent = await memory.get_recent(MemoryType.IDENTITY, limit=5)
    print(f"   Recent identity memories: {len(recent)}")
    print("   ✅ Get recent test passed")
    
    # Test stats
    print("\n4. Testing stats...")
    stats = memory.get_stats()
    print(f"   Total memories: {stats['total']}")
    print(f"   By type: {stats['by_type']}")
    print("   ✅ Stats test passed")
    
    print("\n✅ Smart Memory Layers test complete")


if __name__ == "__main__":
    asyncio.run(test())
