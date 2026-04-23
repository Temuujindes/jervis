"""
Test Refactored JARVIS v4.0
Simple test to verify the new architecture works
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from core import Brain, Config


async def test_refactored():
    """Test refactored JARVIS"""
    print("Testing JARVIS v4.0 Refactored...")
    
    # Initialize
    config = Config()
    brain = Brain(config)
    await brain.initialize()
    
    print(f"\nBrain Status: {brain.get_status()}")
    
    # Test simple command
    print("\n1. Testing: 'open notepad'")
    response = await brain.process_input("open notepad", source="test")
    print(f"Response: {response}")
    
    # Test complex command
    print("\n2. Testing: 'search Python tutorial'")
    response = await brain.process_input("search Python tutorial", source="test")
    print(f"Response: {response}")
    
    # Test memory
    print("\n3. Testing: 'remember my name is Temuujin'")
    response = await brain.process_input("remember my name is Temuujin", source="test")
    print(f"Response: {response}")
    
    # Test recall
    print("\n4. Testing: 'recall my name'")
    response = await brain.process_input("recall my name", source="test")
    print(f"Response: {response}")
    
    # Shutdown
    await brain.shutdown()
    print("\n✅ Test complete")


if __name__ == "__main__":
    asyncio.run(test_refactored())
