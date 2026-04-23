"""
Central Configuration - JARVIS v4.0 Refactor
Single source of truth for all configuration
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List
from dataclasses import dataclass

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


@dataclass
class LLMConfig:
    """LLM configuration"""
    model: str = "llama3"
    url: str = "http://localhost:11434/api/chat"
    timeout: float = 10.0
    max_retries: int = 2
    cache_enabled: bool = True
    cache_ttl: int = 3600  # seconds


@dataclass
class MemoryConfig:
    """Memory configuration"""
    db_path: str = "./data/jarvis_memory.db"
    chroma_path: str = "./chroma_db"
    max_history: int = 50
    memory_decay_days: int = 30
    min_score: float = 0.3


@dataclass
class ExecutionConfig:
    """Execution configuration"""
    max_planning_iterations: int = 3
    action_timeout: float = 30.0
    fallback_to_regex: bool = True
    lazy_load_modules: bool = True


@dataclass
class APIConfig:
    """API configuration"""
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False


@dataclass
class TelegramConfig:
    """Telegram configuration"""
    enabled: bool = True
    token: str = ""
    allowed_users: list = None
    
    def __post_init__(self):
        if self.allowed_users is None:
            self.allowed_users = []


class Config:
    """
    Central configuration manager
    """
    
    def __init__(self):
        """Initialize configuration"""
        self.llm = LLMConfig()
        self.memory = MemoryConfig()
        self.execution = ExecutionConfig()
        self.api = APIConfig()
        self.telegram = TelegramConfig(
            token=os.getenv("TELEGRAM_TOKEN", "8606141450:AAEgZwLsIAlUjDQ1rQ-Wx2ODI7I2LFBsg4o"),
            allowed_users=[8245178159]  # Default user
        )
        
        # Backward compatibility with old config
        self.SAFE_MODE = True
        self.REQUIRE_CONFIRMATION = True
        self.DANGEROUS_ACTIONS = ["delete", "format", "shutdown", "restart"]
        self.ALLOWED_DIRECTORIES = ["./workspace", "./data"]
        
        # Create directories
        Path("./data").mkdir(exist_ok=True)
        Path("./chroma_db").mkdir(exist_ok=True)
        Path("./workspace").mkdir(exist_ok=True)
    
    def update_llm(self, model: str = None, url: str = None, timeout: float = None) -> None:
        """Update LLM configuration"""
        if model:
            self.llm.model = model
        if url:
            self.llm.url = url
        if timeout:
            self.llm.timeout = timeout
    
    def update_memory(self, max_history: int = None, decay_days: int = None) -> None:
        """Update memory configuration"""
        if max_history:
            self.memory.max_history = max_history
        if decay_days:
            self.memory.memory_decay_days = decay_days
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "llm": {
                "model": self.llm.model,
                "url": self.llm.url,
                "timeout": self.llm.timeout,
                "cache_enabled": self.llm.cache_enabled
            },
            "memory": {
                "db_path": self.memory.db_path,
                "max_history": self.memory.max_history,
                "decay_days": self.memory.memory_decay_days
            },
            "execution": {
                "max_iterations": self.execution.max_planning_iterations,
                "action_timeout": self.execution.action_timeout
            },
            "api": {
                "host": self.api.host,
                "port": self.api.port
            }
        }


# Singleton instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get or create singleton instance"""
    global _config
    if _config is None:
        _config = Config()
    return _config


# Backward compatibility - expose to module level
_config_instance = get_config()
SAFE_MODE = _config_instance.SAFE_MODE
REQUIRE_CONFIRMATION = _config_instance.REQUIRE_CONFIRMATION
DANGEROUS_ACTIONS = _config_instance.DANGEROUS_ACTIONS
ALLOWED_DIRECTORIES = _config_instance.ALLOWED_DIRECTORIES
