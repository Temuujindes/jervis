"""
Ollama Client Module
AI chat and reasoning using local Ollama
"""

import requests
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

from config import OLLAMA_URL, OLLAMA_MODEL, SYSTEM_PROMPT

try:
    from brain.vector_memory import get_context, add_conversation
    VECTOR_MEMORY_AVAILABLE = True
except ImportError:
    VECTOR_MEMORY_AVAILABLE = False
    logger.warning("Vector memory not available")


def chat(message: str, history: Optional[List[dict]] = None) -> str:
    """
    Send message to Ollama and get response
    
    Args:
        message (str): User message
        history (list): Conversation history
        
    Returns:
        str: AI response
    """
    if not is_online():
        return "Ollama is offline. Please ensure Ollama is running."
    
    try:
        # Get relevant memories if available
        memory_context = ""
        if VECTOR_MEMORY_AVAILABLE:
            try:
                memory_context = get_context(message, n=3)
            except Exception as e:
                logger.warning(f"Error getting memory context: {e}")
        
        # Build messages
        messages = []
        
        # Add system prompt with memory context
        enhanced_system = SYSTEM_PROMPT
        if memory_context:
            enhanced_system = f"{SYSTEM_PROMPT}\n\n{memory_context}"
        
        messages.append({
            "role": "system",
            "content": enhanced_system
        })
        
        # Add history (last 10 messages)
        if history:
            messages.extend(history[-10:])
        
        # Add current message
        messages.append({
            "role": "user",
            "content": message
        })
        
        # Send request
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False
            },
            timeout=120
        )
        
        response.raise_for_status()
        
        # Extract response
        data = response.json()
        ai_response = data.get("message", {}).get("content", "")
        
        logger.info(f"AI Response: {ai_response[:100]}...")
        
        # Store conversation in vector memory
        if VECTOR_MEMORY_AVAILABLE:
            try:
                add_conversation(message, ai_response)
            except Exception as e:
                logger.warning(f"Error storing conversation: {e}")
        
        return ai_response
        
    except requests.exceptions.Timeout:
        logger.error("Ollama request timed out")
        return "Request timed out. Please try again."
    except requests.exceptions.ConnectionError:
        logger.error("Cannot connect to Ollama")
        return "Cannot connect to Ollama. Please ensure it's running."
    except Exception as e:
        logger.error(f"Error chatting with Ollama: {e}")
        return f"Error: {str(e)}"


def is_online() -> bool:
    """
    Check if Ollama is online
    
    Returns:
        bool: True if online
    """
    try:
        response = requests.get(
            OLLAMA_URL.replace("/api/chat", "/api/tags"),
            timeout=5
        )
        return response.status_code == 200
    except:
        return False


def test() -> None:
    """
    Test Ollama by asking "What is AI?"
    """
    print("Testing Ollama client...")
    
    if not is_online():
        print("Ollama is offline. Please start Ollama first.")
        return
    
    print("Asking: What is AI?")
    response = chat("What is AI?")
    print(f"Response: {response}")
    print("Ollama client test complete.")


if __name__ == "__main__":
    test()
