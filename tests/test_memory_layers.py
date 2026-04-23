"""
Test Smart Memory Layers
v4.0 upgrade #7
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.memory.layers import SmartMemoryLayers, MemoryType, MemoryItem


def test_memory_item():
    """Test MemoryItem dataclass"""
    item = MemoryItem(
        content="test memory",
        memory_type=MemoryType.IDENTITY,
        importance=0.8
    )
    
    assert item.content == "test memory"
    assert item.memory_type == MemoryType.IDENTITY
    assert item.importance == 0.8


@pytest.mark.asyncio
async def test_add_memory():
    """Test adding memory"""
    memory = SmartMemoryLayers()
    
    result = await memory.add_memory("test", MemoryType.IDENTITY)
    
    assert result is True


@pytest.mark.asyncio
async def test_query_memory():
    """Test querying memory"""
    memory = SmartMemoryLayers()
    
    # Add a memory
    await memory.add_memory("Python programming", MemoryType.SKILL)
    
    # Query it
    results = await memory.query_memory("Python", MemoryType.SKILL)
    
    assert isinstance(results, list)


@pytest.mark.asyncio
async def test_get_recent():
    """Test getting recent memories"""
    memory = SmartMemoryLayers()
    
    await memory.add_memory("test1", MemoryType.EPISODIC)
    await memory.add_memory("test2", MemoryType.EPISODIC)
    
    recent = await memory.get_recent(MemoryType.EPISODIC, limit=5)
    
    assert isinstance(recent, list)


def test_stats():
    """Test memory statistics"""
    memory = SmartMemoryLayers()
    
    stats = memory.get_stats()
    
    assert "total" in stats
    assert "by_type" in stats


if __name__ == "__main__":
    # Run tests without pytest
    print("Running Smart Memory Layers tests...")
    
    # Test memory item
    print("\n1. Testing memory item...")
    item = MemoryItem("test", MemoryType.IDENTITY, 0.8)
    assert item.content == "test"
    print("   ✅ Memory item test passed")
    
    # Test add memory
    print("\n2. Testing add memory...")
    async def test_add():
        memory = SmartMemoryLayers()
        result = await memory.add_memory("test", MemoryType.IDENTITY)
        assert result is True
        print("   ✅ Add memory test passed")
    
    asyncio.run(test_add())
    
    # Test query
    print("\n3. Testing query memory...")
    async def test_query():
        memory = SmartMemoryLayers()
        await memory.add_memory("Python", MemoryType.SKILL)
        results = await memory.query_memory("Python", MemoryType.SKILL)
        print(f"   Found {len(results)} results")
        print("   ✅ Query memory test passed")
    
    asyncio.run(test_query())
    
    # Test stats
    print("\n4. Testing stats...")
    memory = SmartMemoryLayers()
    stats = memory.get_stats()
    print(f"   Total: {stats['total']}")
    print("   ✅ Stats test passed")
    
    print("\n✅ All tests complete")
