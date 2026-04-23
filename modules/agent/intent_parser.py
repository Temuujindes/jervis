"""
Intent Parser for JARVIS
Parses user input to determine intent and extract parameters
"""

import logging
import re
from typing import Dict, List, Optional, Any
from enum import Enum

logger = logging.getLogger(__name__)


class IntentType(Enum):
    """Intent types for user commands"""
    OPEN_APP = "open_app"
    WEB_SEARCH = "web_search"
    NAVIGATE_BROWSER = "navigate_browser"
    DESKTOP_CONTROL = "desktop_control"
    FILE_OPERATION = "file_operation"
    SYSTEM_COMMAND = "system_command"
    INFORMATION = "information"
    CONVERSATION = "conversation"


class IntentParser:
    """
    Parses user input to determine intent and extract parameters
    """
    
    def __init__(self):
        """
        Initialize intent parser with patterns
        """
        self.patterns = {
            IntentType.OPEN_APP: [
                r'open\s+(.+)',
                r'launch\s+(.+)',
                r'start\s+(.+)',
                r'run\s+(.+)'
            ],
            IntentType.WEB_SEARCH: [
                r'search\s+(?:for\s+)?(.+)',
                r'google\s+(.+)',
                r'look\s+up\s+(.+)'
            ],
            IntentType.NAVIGATE_BROWSER: [
                r'go\s+to\s+(.+)',
                r'navigate\s+to\s+(.+)',
                r'open\s+(?:https?://)?(.+)'
            ],
            IntentType.DESKTOP_CONTROL: [
                r'click\s+(.+)',
                r'type\s+(.+)',
                r'press\s+(.+)',
                r'move\s+(?:mouse\s+)?(?:to\s+)?(.+)'
            ],
            IntentType.FILE_OPERATION: [
                r'create\s+(?:a\s+)?(?:file|folder)\s+(?:called\s+)?(.+)',
                r'delete\s+(?:the\s+)?(?:file|folder)\s+(.+)',
                r'copy\s+(.+)\s+to\s+(.+)',
                r'move\s+(.+)\s+to\s+(.+)'
            ],
            IntentType.SYSTEM_COMMAND: [
                r'shutdown',
                r'restart',
                r'sleep',
                r'(?:(?:take|capture)\s+)?screenshot'
            ]
        }
        
        logger.info("Intent parser initialized")
    
    def parse(self, user_input: str) -> Dict[str, Any]:
        """
        Parse user input to determine intent and extract parameters
        
        Args:
            user_input (str): User input text
            
        Returns:
            Dict: Parsed intent with type and parameters
        """
        user_input_lower = user_input.lower().strip()
        
        # Try to match patterns
        for intent_type, patterns in self.patterns.items():
            for pattern in patterns:
                match = re.search(pattern, user_input_lower)
                if match:
                    params = self._extract_parameters(match, intent_type)
                    logger.info(f"Intent detected: {intent_type.value}, params: {params}")
                    return {
                        "intent": intent_type,
                        "confidence": 0.9,
                        "parameters": params,
                        "original_input": user_input
                    }
        
        # Default to conversation intent
        logger.info("No specific intent detected, defaulting to conversation")
        return {
            "intent": IntentType.CONVERSATION,
            "confidence": 0.5,
            "parameters": {"query": user_input},
            "original_input": user_input
        }
    
    def _extract_parameters(self, match, intent_type: IntentType) -> Dict[str, Any]:
        """
        Extract parameters from regex match
        
        Args:
            match: Regex match object
            intent_type (IntentType): Type of intent
            
        Returns:
            Dict: Extracted parameters
        """
        params = {}
        
        if intent_type == IntentType.OPEN_APP:
            params["app_name"] = match.group(1).strip()
        elif intent_type == IntentType.WEB_SEARCH:
            params["query"] = match.group(1).strip()
        elif intent_type == IntentType.NAVIGATE_BROWSER:
            params["url"] = match.group(1).strip()
        elif intent_type == IntentType.DESKTOP_CONTROL:
            params["action"] = match.group(0).split()[0]
            params["target"] = match.group(1).strip()
        elif intent_type == IntentType.FILE_OPERATION:
            if len(match.groups()) == 2:
                params["source"] = match.group(1).strip()
                params["destination"] = match.group(2).strip()
            else:
                params["target"] = match.group(1).strip()
        elif intent_type == IntentType.SYSTEM_COMMAND:
            params["command"] = match.group(0)
        
        return params
    
    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract named entities from text (simplified)
        
        Args:
            text (str): Input text
            
        Returns:
            List[Dict]: Extracted entities
        """
        entities = []
        
        # Extract URLs
        url_pattern = r'https?://[^\s]+'
        for url in re.findall(url_pattern, text):
            entities.append({"type": "url", "value": url})
        
        # Extract file paths
        file_pattern = r'[A-Za-z]:\\[^\\/:*?"<>|]+(?:\\[^\\/:*?"<>|]+)*'
        for path in re.findall(file_pattern, text):
            entities.append({"type": "file_path", "value": path})
        
        # Extract numbers
        number_pattern = r'\b\d+(?:\.\d+)?\b'
        for number in re.findall(number_pattern, text):
            entities.append({"type": "number", "value": float(number)})
        
        return entities
