"""
Brain Module
AI reasoning and memory management
"""

from .ollama_client import chat, is_online, test
from .memory import save_conversation, get_history, remember, recall, clear_history, test
from .vector_memory import add_memory, search_memory, test

__all__ = ['chat', 'is_online', 'test', 'save_conversation', 'get_history', 'remember', 'recall', 'clear_history', 'add_memory', 'search_memory']
