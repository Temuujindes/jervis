"""
Intent Parser - JARVIS v4.0 Refactor
Simplified intent parser with LLM fallback
"""

import asyncio
import logging
import re
import sys
from pathlib import Path
from typing import Dict, Any, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class IntentParser:
    """
    Simplified intent parser
    
    Uses LLM for complex queries, regex for simple ones
    """
    
    def __init__(self, llm_client, config):
        """
        Initialize intent parser
        
        Args:
            llm_client: LLM client instance
            config: Execution configuration
        """
        self.llm_client = llm_client
        self.config = config
        self._patterns = self._build_patterns()
        logger.info("Intent parser initialized")
    
    def _build_patterns(self) -> Dict[str, re.Pattern]:
        """Build regex patterns for simple intents"""
        return {
            "open_app": re.compile(r'open\s+(.+)', re.IGNORECASE),
            "web_search": re.compile(r'search\s+(.+)', re.IGNORECASE),
            "youtube": re.compile(r'youtube\s+(.+)', re.IGNORECASE),
            "type_text": re.compile(r'type\s+(.+)', re.IGNORECASE),
            "screenshot": re.compile(r'screenshot', re.IGNORECASE),
            "remember": re.compile(r'remember\s+(.+)', re.IGNORECASE),
            "recall": re.compile(r'recall\s*(.+)?', re.IGNORECASE),
        }
    
    async def parse(self, user_input: str) -> Dict[str, Any]:
        """
        Parse user input into intent
        
        Args:
            user_input: User input text
            
        Returns:
            Intent dictionary
        """
        # Try regex first for simple commands
        intent = self._regex_parse(user_input)
        if intent:
            return intent
        
        # Use LLM for complex queries
        if self.llm_client and self.config.fallback_to_regex is False:
            return await self._llm_parse(user_input)
        
        # Default to unknown
        return {"intent": "unknown", "params": {"input": user_input}}
    
    def _regex_parse(self, user_input: str) -> Optional[Dict[str, Any]]:
        """
        Parse using regex patterns
        
        Args:
            user_input: User input
            
        Returns:
            Intent or None
        """
        for intent_name, pattern in self._patterns.items():
            match = pattern.search(user_input)
            if match:
                params = match.group(1).strip() if match.groups() else {}
                return {
                    "intent": intent_name,
                    "params": params if isinstance(params, dict) else {"query": params}
                }
        
        return None
    
    async def _llm_parse(self, user_input: str) -> Dict[str, Any]:
        """
        Parse using LLM
        
        Args:
            user_input: User input
            
        Returns:
            Intent dictionary
        """
        system_prompt = """You are JARVIS intent parser. Parse user input into JSON.

Output format:
{
  "intent": "intent_name",
  "params": {"key": "value"}
}

Available intents: open_app, web_search, youtube, type_text, screenshot, remember, recall, ai_chat"""
        
        try:
            response = await self.llm_client.chat(
                prompt=user_input,
                system_prompt=system_prompt
            )
            
            if response.text:
                import json
                return json.loads(response.text)
        
        except Exception as e:
            logger.error(f"LLM parse error: {e}")
        
        return {"intent": "ai_chat", "params": {"input": user_input}}
