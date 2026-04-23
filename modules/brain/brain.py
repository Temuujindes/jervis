"""
AI Brain for JARVIS
Handles communication with Ollama for local LLM inference
"""

import requests
import logging
from typing import Dict, List, Optional
from config import OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT, SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class Brain:
    """
    AI Brain that connects to Ollama for processing
    """
    
    def __init__(self):
        """
        Initialize the brain with system prompt
        """
        self.system_prompt = SYSTEM_PROMPT
        self.conversation_history: List[Dict] = []
        self.model = OLLAMA_MODEL
        logger.info(f"Brain initialized with model: {self.model}")
    
    def ask(self, user_message: str, conversation_context: Optional[List[Dict]] = None) -> str:
        """
        Send user message to Ollama and get response
        
        Args:
            user_message (str): User's input message
            conversation_context (Optional[List[Dict]]): Additional conversation context
            
        Returns:
            str: AI response
        """
        try:
            # Build messages array
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # Add conversation history
            if conversation_context:
                messages.extend(conversation_context)
            else:
                messages.extend(self.conversation_history)
            
            # Add current user message
            messages.append({"role": "user", "content": user_message})
            
            # Call Ollama API
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "num_predict": 500
                }
            }
            
            logger.debug(f"Sending request to Ollama: {OLLAMA_URL}")
            response = requests.post(OLLAMA_URL, json=payload, timeout=OLLAMA_TIMEOUT)
            response.raise_for_status()
            
            # Parse response
            result = response.json()
            ai_response = result.get("message", {}).get("content", "")
            
            # Update conversation history
            self._update_history(user_message, ai_response)
            
            logger.info(f"AI Response generated: {ai_response[:100]}...")
            return ai_response
            
        except requests.exceptions.ConnectionError:
            error_msg = "Cannot connect to Ollama. Make sure Ollama is running."
            logger.error(error_msg)
            return error_msg
        except requests.exceptions.Timeout:
            error_msg = "Ollama request timed out. Please try again."
            logger.error(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"Error in brain.ask: {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def _update_history(self, user_message: str, ai_response: str):
        """
        Update conversation history
        
        Args:
            user_message (str): User message
            ai_response (str): AI response
        """
        self.conversation_history.append({"role": "user", "content": user_message})
        self.conversation_history.append({"role": "assistant", "content": ai_response})
        
        # Keep conversation history manageable
        max_history = 20
        if len(self.conversation_history) > max_history:
            self.conversation_history = self.conversation_history[-max_history:]
    
    def clear_history(self):
        """
        Clear conversation history
        """
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def get_history(self) -> List[Dict]:
        """
        Get current conversation history
        
        Returns:
            List[Dict]: Conversation history
        """
        return self.conversation_history
    
    def set_system_prompt(self, prompt: str):
        """
        Set custom system prompt
        
        Args:
            prompt (str): New system prompt
        """
        self.system_prompt = prompt
        logger.info("System prompt updated")
    
    def check_connection(self) -> bool:
        """
        Check if Ollama is running and accessible
        
        Returns:
            bool: True if connected, False otherwise
        """
        try:
            response = requests.get(f"http://localhost:11434/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama connection check failed: {e}")
            return False
