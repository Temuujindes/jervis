"""
Vector Memory Module
ChromaDB long-term semantic memory
"""

import logging
from typing import List, Dict, Optional
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent))

logger = logging.getLogger(__name__)

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    logger.warning("chromadb not available")

try:
    from config import CHROMA_PATH
except ImportError:
    CHROMA_PATH = "./chroma_db"


# Global Chroma client
_chroma_client = None
_collection = None


def init_memory() -> None:
    """
    Initialize ChromaDB client and collection
    
    Called at startup to ensure memory is ready
    """
    if not CHROMADB_AVAILABLE:
        logger.warning("ChromaDB not available, using SQLite fallback only")
        return
    
    try:
        client = _get_client()
        collection = _get_collection()
        if client and collection:
            logger.info("✅ Vector memory (ChromaDB) initialized")
        else:
            logger.warning("ChromaDB initialization failed")
    except Exception as e:
        logger.error(f"Error initializing vector memory: {e}")


def _get_client():
    """
    Get or initialize ChromaDB client
    
    Returns:
        chromadb.Client or None
    """
    global _chroma_client
    if _chroma_client is None and CHROMADB_AVAILABLE:
        try:
            _chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
            logger.info(f"ChromaDB client initialized at {CHROMA_PATH}")
        except Exception as e:
            logger.error(f"Error initializing ChromaDB: {e}")
    return _chroma_client


def _get_collection():
    """
    Get or create memory collection
    
    Returns:
        chromadb.Collection or None
    """
    global _collection
    if _collection is None:
        client = _get_client()
        if client:
            try:
                _collection = client.get_or_create_collection(
                    name="jarvis_memory",
                    metadata={"description": "JARVIS long-term semantic memory"}
                )
                logger.info("ChromaDB collection ready")
            except Exception as e:
                logger.error(f"Error getting collection: {e}")
    return _collection


def add_memory(text: str, metadata: Optional[Dict] = None) -> None:
    """
    Add memory to vector store
    
    Args:
        text (str): Text to remember
        metadata (dict): Optional metadata
    """
    if not CHROMADB_AVAILABLE:
        logger.warning("ChromaDB not available")
        return
    
    collection = _get_collection()
    if collection is None:
        return
    
    try:
        import uuid
        memory_id = str(uuid.uuid4())
        
        collection.add(
            documents=[text],
            metadatas=[metadata or {}],
            ids=[memory_id]
        )
        
        logger.debug(f"Memory added: {text[:50]}...")
    except Exception as e:
        logger.error(f"Error adding memory: {e}")


def add_conversation(user: str, jarvis: str) -> None:
    """
    Store conversation in vector memory
    
    Args:
        user (str): User's message
        jarvis (str): JARVIS's response
    """
    text = f"User: {user}\nJARVIS: {jarvis}"
    metadata = {
        "type": "conversation",
        "timestamp": datetime.now().isoformat()
    }
    add_memory(text, metadata)


def get_context(query: str, n: int = 3) -> str:
    """
    Get relevant memories as context string
    
    Args:
        query (str): Query to search for
        n (int): Number of memories to retrieve
        
    Returns:
        str: Formatted context string
    """
    results = search_memory(query, n=n)
    
    if not results:
        return ""
    
    context_lines = ["Relevant memories:"]
    for result in results:
        context_lines.append(f"- {result['text']}")
    
    return "\n".join(context_lines)


def remember_preference(key: str, value: str) -> None:
    """
    Store user preference
    
    Args:
        key (str): Preference key
        value (str): Preference value
    """
    text = f"User preference: {key} = {value}"
    metadata = {
        "type": "preference",
        "key": key,
        "timestamp": datetime.now().isoformat()
    }
    add_memory(text, metadata)


def clear_memory() -> None:
    """
    Clear all memories from vector store
    """
    if not CHROMADB_AVAILABLE:
        logger.warning("ChromaDB not available")
        return
    
    collection = _get_collection()
    if collection is None:
        return
    
    try:
        # Get all IDs and delete them
        results = collection.get()
        if results and results.get('ids'):
            collection.delete(ids=results['ids'])
            logger.info("Vector memory cleared")
    except Exception as e:
        logger.error(f"Error clearing memory: {e}")


def search_memory(query: str, n: int = 5) -> List[Dict]:
    """
    Search memory semantically
    
    Args:
        query (str): Search query
        n (int): Number of results
        
    Returns:
        list: Search results
    """
    if not CHROMADB_AVAILABLE:
        logger.warning("ChromaDB not available")
        return []
    
    collection = _get_collection()
    if collection is None:
        return []
    
    try:
        results = collection.query(
            query_texts=[query],
            n_results=n
        )
        
        # Format results
        formatted = []
        if results['documents'] and results['documents'][0]:
            metadatas = results.get('metadatas', [[]])
            distances = results.get('distances', [[]])
            
            for i, doc in enumerate(results['documents'][0]):
                formatted.append({
                    'text': doc,
                    'metadata': metadatas[0][i] if i < len(metadatas[0]) else {},
                    'distance': distances[0][i] if i < len(distances[0]) else 0
                })
        
        logger.debug(f"Found {len(formatted)} memories for: {query[:30]}...")
        return formatted
    except Exception as e:
        logger.error(f"Error searching memory: {e}")
        return []


def test() -> None:
    """
    Test vector memory
    """
    print("Testing vector memory...")
    
    if not CHROMADB_AVAILABLE:
        print("❌ ChromaDB not available, skipping test")
        return
    
    # Initialize
    init_memory()
    
    # Clear previous test data
    clear_memory()
    
    # Add test memories
    print("Adding test memories...")
    add_memory("User likes dark mode", {"type": "preference"})
    add_memory("User's name is Temuujin", {"type": "personal"})
    add_memory("User wakes up at 7am", {"type": "schedule"})
    
    # Search tests
    print("\nSearching for 'dark mode preference':")
    results = search_memory("dark mode preference", n=3)
    for result in results:
        print(f"  - {result['text']}")
    
    print("\nSearching for 'what is my name':")
    results = search_memory("what is my name", n=3)
    for result in results:
        print(f"  - {result['text']}")
    
    # Test context retrieval
    print("\nTesting get_context:")
    context = get_context("user preferences", n=2)
    print(context)
    
    # Test conversation storage
    print("\nTesting add_conversation:")
    add_conversation("I like dark mode", "I'll remember that preference.")
    results = search_memory("dark mode", n=1)
    for result in results:
        print(f"  - {result['text']}")
    
    # Test preference storage
    print("\nTesting remember_preference:")
    remember_preference("theme", "dark")
    results = search_memory("theme preference", n=1)
    for result in results:
        print(f"  - {result['text']}")
    
    print("\n✅ Vector memory test complete.")


if __name__ == "__main__":
    test()
