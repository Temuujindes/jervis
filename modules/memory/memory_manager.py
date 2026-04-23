"""
Memory Manager for JARVIS
Handles persistent storage using JSON or SQLite
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging

from config import MEMORY_TYPE, MEMORY_FILE, MEMORY_DB, MAX_CONVERSATION_HISTORY

logger = logging.getLogger(__name__)


class MemoryManager:
    """
    Manages persistent storage for JARVIS
    Supports both JSON and SQLite backends
    """
    
    def __init__(self):
        """
        Initialize memory manager with configured backend
        """
        self.backend = MEMORY_TYPE
        self._initialize_backend()
        logger.info(f"Memory manager initialized with {self.backend} backend")
    
    def _initialize_backend(self):
        """
        Initialize the storage backend
        """
        if self.backend == "json":
            self._init_json_backend()
        elif self.backend == "sqlite":
            self._init_sqlite_backend()
        else:
            raise ValueError(f"Unsupported memory backend: {self.backend}")
    
    def _init_json_backend(self):
        """
        Initialize JSON-based storage
        """
        self.memory_file = MEMORY_FILE
        if not self.memory_file.exists():
            self._create_json_structure()
    
    def _create_json_structure(self):
        """
        Create initial JSON structure
        """
        initial_data = {
            "user_profile": {
                "name": "",
                "preferences": {},
                "created_at": datetime.now().isoformat()
            },
            "conversation_history": [],
            "tasks": [],
            "knowledge_base": {}
        }
        self._save_json(initial_data)
    
    def _load_json(self) -> Dict:
        """
        Load data from JSON file
        
        Returns:
            Dict: Loaded data
        """
        try:
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            logger.warning("JSON memory file not found or corrupted, creating new")
            self._create_json_structure()
            return self._load_json()
    
    def _save_json(self, data: Dict):
        """
        Save data to JSON file
        
        Args:
            data (Dict): Data to save
        """
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving JSON memory: {e}")
    
    def _init_sqlite_backend(self):
        """
        Initialize SQLite database
        """
        self.db_path = MEMORY_DB
        self._create_sqlite_tables()
    
    def _create_sqlite_tables(self):
        """
        Create SQLite tables
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # User profile table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_profile (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Conversation history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tasks table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP
                )
            """)
            
            conn.commit()
            conn.close()
            logger.info("SQLite database initialized")
            
        except Exception as e:
            logger.error(f"Error initializing SQLite database: {e}")
    
    def get_user_profile(self) -> Dict:
        """
        Get user profile data
        
        Returns:
            Dict: User profile
        """
        if self.backend == "json":
            data = self._load_json()
            return data.get("user_profile", {})
        elif self.backend == "sqlite":
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT key, value FROM user_profile")
            rows = cursor.fetchall()
            conn.close()
            return {row[0]: row[1] for row in rows}
    
    def update_user_profile(self, key: str, value: Any):
        """
        Update user profile
        
        Args:
            key (str): Profile key
            value (Any): Profile value
        """
        if self.backend == "json":
            data = self._load_json()
            data["user_profile"][key] = value
            self._save_json(data)
        elif self.backend == "sqlite":
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO user_profile (key, value, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
            """, (key, str(value)))
            conn.commit()
            conn.close()
    
    def add_conversation(self, role: str, content: str):
        """
        Add conversation entry
        
        Args:
            role (str): Role (user/assistant)
            content (str): Conversation content
        """
        if self.backend == "json":
            data = self._load_json()
            data["conversation_history"].append({
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat()
            })
            # Trim history if too long
            if len(data["conversation_history"]) > MAX_CONVERSATION_HISTORY * 2:
                data["conversation_history"] = data["conversation_history"][-MAX_CONVERSATION_HISTORY * 2:]
            self._save_json(data)
        elif self.backend == "sqlite":
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO conversations (role, content)
                VALUES (?, ?)
            """, (role, content))
            conn.commit()
            # Trim old conversations
            cursor.execute("""
                DELETE FROM conversations 
                WHERE id NOT IN (
                    SELECT id FROM conversations 
                    ORDER BY id DESC LIMIT ?
                )
            """, (MAX_CONVERSATION_HISTORY * 2,))
            conn.commit()
            conn.close()
    
    def get_conversation_history(self, limit: int = MAX_CONVERSATION_HISTORY) -> List[Dict]:
        """
        Get conversation history
        
        Args:
            limit (int): Maximum number of entries
            
        Returns:
            List[Dict]: Conversation history
        """
        if self.backend == "json":
            data = self._load_json()
            return data["conversation_history"][-limit:]
        elif self.backend == "sqlite":
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT role, content, timestamp 
                FROM conversations 
                ORDER BY id DESC 
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            conn.close()
            return [
                {"role": row[0], "content": row[1], "timestamp": row[2]}
                for row in reversed(rows)
            ]
    
    def add_task(self, task: str):
        """
        Add task to memory
        
        Args:
            task (str): Task description
        """
        if self.backend == "json":
            data = self._load_json()
            data["tasks"].append({
                "task": task,
                "status": "pending",
                "created_at": datetime.now().isoformat()
            })
            self._save_json(data)
        elif self.backend == "sqlite":
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO tasks (task, status)
                VALUES (?, 'pending')
            """, (task,))
            conn.commit()
            conn.close()
    
    def update_task_status(self, task_id: int, status: str):
        """
        Update task status
        
        Args:
            task_id (int): Task ID
            status (str): New status
        """
        if self.backend == "sqlite":
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            if status == "completed":
                cursor.execute("""
                    UPDATE tasks 
                    SET status = ?, completed_at = CURRENT_TIMESTAMP 
                    WHERE id = ?
                """, (status, task_id))
            else:
                cursor.execute("""
                    UPDATE tasks 
                    SET status = ? 
                    WHERE id = ?
                """, (status, task_id))
            conn.commit()
            conn.close()
    
    def get_tasks(self, status: Optional[str] = None) -> List[Dict]:
        """
        Get tasks
        
        Args:
            status (Optional[str]): Filter by status
            
        Returns:
            List[Dict]: Tasks
        """
        if self.backend == "json":
            data = self._load_json()
            tasks = data["tasks"]
            if status:
                tasks = [t for t in tasks if t["status"] == status]
            return tasks
        elif self.backend == "sqlite":
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            if status:
                cursor.execute("""
                    SELECT id, task, status, created_at, completed_at 
                    FROM tasks 
                    WHERE status = ?
                    ORDER BY created_at DESC
                """, (status,))
            else:
                cursor.execute("""
                    SELECT id, task, status, created_at, completed_at 
                    FROM tasks 
                    ORDER BY created_at DESC
                """)
            rows = cursor.fetchall()
            conn.close()
            return [
                {
                    "id": row[0],
                    "task": row[1],
                    "status": row[2],
                    "created_at": row[3],
                    "completed_at": row[4]
                }
                for row in rows
            ]
    
    def clear_conversation_history(self):
        """
        Clear conversation history
        """
        if self.backend == "json":
            data = self._load_json()
            data["conversation_history"] = []
            self._save_json(data)
        elif self.backend == "sqlite":
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM conversations")
            conn.commit()
            conn.close()
        logger.info("Conversation history cleared")
