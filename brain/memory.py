"""
Memory Module
SQLite short-term memory for conversations and preferences
"""

import sqlite3
import logging
from typing import List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

from config import DB_PATH, MAX_HISTORY


def _get_connection():
    """
    Get SQLite connection
    
    Returns:
        sqlite3.Connection
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _init_db():
    """
    Initialize database tables
    """
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Conversations table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Preferences table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS preferences (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
    logger.info("Database initialized")


# Initialize on import
try:
    _init_db()
except Exception as e:
    logger.error(f"Error initializing database: {e}")


def save_conversation(user: str, jarvis: str) -> None:
    """
    Save conversation to database
    
    Args:
        user (str): User message
        jarvis (str): JARVIS response
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO conversations (role, content) VALUES (?, ?)",
            ("user", user)
        )
        cursor.execute(
            "INSERT INTO conversations (role, content) VALUES (?, ?)",
            ("assistant", jarvis)
        )
        
        conn.commit()
        conn.close()
        logger.debug("Conversation saved")
    except Exception as e:
        logger.error(f"Error saving conversation: {e}")


def get_history(n: int = MAX_HISTORY) -> List[dict]:
    """
    Get conversation history
    
    Args:
        n (int): Number of recent messages
        
    Returns:
        list: Conversation history
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT role, content FROM conversations ORDER BY timestamp DESC LIMIT ?",
            (n * 2,)
        )
        
        rows = cursor.fetchall()
        conn.close()
        
        # Convert to list of dicts (reverse to get chronological order)
        history = [
            {"role": row["role"], "content": row["content"]}
            for row in reversed(rows)
        ]
        
        return history
    except Exception as e:
        logger.error(f"Error getting history: {e}")
        return []


def remember(key: str, value: str) -> None:
    """
    Remember a preference
    
    Args:
        key (str): Preference key
        value (str): Preference value
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """
            INSERT OR REPLACE INTO preferences (key, value, timestamp)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            """,
            (key, value)
        )
        
        conn.commit()
        conn.close()
        logger.debug(f"Remembered: {key} = {value}")
    except Exception as e:
        logger.error(f"Error remembering: {e}")


def recall(key: str) -> Optional[str]:
    """
    Recall a preference
    
    Args:
        key (str): Preference key
        
    Returns:
        str or None: Preference value
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT value FROM preferences WHERE key = ?",
            (key,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return row["value"]
        return None
    except Exception as e:
        logger.error(f"Error recalling: {e}")
        return None


def clear_history() -> None:
    """
    Clear conversation history
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM conversations")
        
        conn.commit()
        conn.close()
        logger.info("Conversation history cleared")
    except Exception as e:
        logger.error(f"Error clearing history: {e}")


def test() -> None:
    """
    Test memory module
    """
    print("Testing memory module...")
    
    # Test remember/recall
    remember("test_key", "test_value")
    value = recall("test_key")
    print(f"Recalled: {value}")
    
    # Test conversation
    save_conversation("Hello", "Hi there!")
    history = get_history(1)
    print(f"History: {history}")
    
    # Clear
    clear_history()
    
    print("Memory test complete.")


if __name__ == "__main__":
    test()
