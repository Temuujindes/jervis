"""
Intent Parser Module
Parse user commands into structured intents
v4.0 - LLM-based parsing with regex fallback
"""

import asyncio
import re
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

# Try to import LLM parser (v4.0)
try:
    from modules.intent.llm_parser import get_llm_parser, IntentResult
    LLM_PARSER_AVAILABLE = True
except ImportError:
    LLM_PARSER_AVAILABLE = False
    logger.warning("LLM parser not available, using regex only")

# Flag to enable/disable LLM parsing
USE_LLM_PARSER = True


def parse(text: str) -> Dict:
    """
    Parse user text into intent and parameters (sync wrapper)
    
    Args:
        text (str): User input
        
    Returns:
        dict: Parsed intent with parameters
    """
    # Try LLM parser if available and enabled
    if USE_LLM_PARSER and LLM_PARSER_AVAILABLE:
        try:
            # Run async parser in event loop
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If loop is running, create task
                result = asyncio.run_coroutine_threadsafe(
                    _async_parse(text), loop
                ).result(timeout=3.0)
            else:
                # If no loop, run directly
                result = asyncio.run(_async_parse(text))
            
            # Convert IntentResult to dict format
            return {
                'intent': result.intent,
                'params': result.params,
                'confidence': result.confidence
            }
        except Exception as e:
            logger.warning(f"LLM parsing failed, using regex: {e}")
            return _regex_parse(text)
    
    # Fallback to regex
    return _regex_parse(text)


async def _async_parse(text: str) -> IntentResult:
    """
    Async wrapper for LLM parsing
    
    Args:
        text: User input
        
    Returns:
        IntentResult
    """
    parser = get_llm_parser()
    return await parser.parse(text)


def _regex_parse(text: str) -> Dict:
    """
    Parse user text into intent and parameters using regex (fallback)
    
    Args:
        text (str): User input
        
    Returns:
        dict: Parsed intent with parameters
    """
    text_lower = text.lower().strip()
    
    # Plan trigger keywords (complex multi-step tasks)
    plan_keywords = [
        "research and", "find and save", "search and write",
        "create a report", "make a presentation", "analyze and",
        "summarize and save", "look up and create",
        "find information about", "compile a list of"
    ]
    
    for keyword in plan_keywords:
        if keyword in text_lower:
            logger.info(f"Plan trigger detected: '{keyword}'")
            return {'intent': 'plan', 'task': text}
    
    # Intent patterns
    patterns = {
        # Open applications
        r'^(open|launch|start)\s+(.+)$': lambda m: {'intent': 'open_app', 'app': m.group(2).strip()},
        
        # Close applications
        r'^(close|kill|quit)\s+(.+)$': lambda m: {'intent': 'close_app', 'app': m.group(2).strip()},
        
        # Web search
        r'^(search|google|bing)\s+(.+)$': lambda m: {'intent': 'web_search', 'query': m.group(2).strip()},
        
        # Open URL
        r'^(go to|open|navigate to)\s+(.+?)(?:\.com|\.org|\.net|\.io)?$': lambda m: {'intent': 'open_url', 'url': m.group(2).strip()},
        
        # YouTube
        r'^(youtube|play on youtube)\s+(.+)$': lambda m: {'intent': 'youtube', 'query': m.group(2).strip()},
        
        # Type text
        r'^(type|write)\s+(.+)$': lambda m: {'intent': 'type_text', 'text': m.group(2).strip()},
        
        # Create file
        r'^(create|make)\s+(?:file\s+)?(.+)$': lambda m: {'intent': 'create_file', 'name': m.group(2).strip()},
        
        # Read file
        r'^(read|open)\s+(?:file\s+)?(.+)$': lambda m: {'intent': 'read_file', 'name': m.group(2).strip()},
        
        # Remember
        r'^(remember|save)\s+(.+)$': lambda m: {'intent': 'remember', 'text': m.group(2).strip()},
        
        # Recall
        r'^(recall|what is|who am i|what do you know about me|tell me about me)\s*(.+)?$': lambda m: {'intent': 'recall', 'key': m.group(2).strip() if m.group(2) else 'all'},
        
        # Screenshot
        r'^(screenshot|take screenshot|screen capture)$': lambda m: {'intent': 'screenshot'},
        
        # Smart home
        r'^(turn on|turn off|toggle)\s+(.+)$': lambda m: {'intent': 'smart_home', 'action': m.group(1), 'entity': m.group(2).strip()},
        
        # AI chat (questions, conversations)
        r'^(how are you|what is|who is|why|when|where|explain|tell me about).*$': lambda m: {'intent': 'ai_chat'},
    }
    
    # Try to match patterns
    for pattern, handler in patterns.items():
        match = re.match(pattern, text_lower)
        if match:
            result = handler(match)
            logger.info(f"Parsed intent: {result}")
            return result
    
    # Complex multi-step tasks (default to planner)
    if len(text_lower.split()) > 5:
        logger.info("Complex task detected, routing to planner")
        return {'intent': 'plan', 'task': text}
    
    # Default to AI chat
    logger.info("No specific intent, defaulting to ai_chat")
    return {'intent': 'ai_chat'}


def test() -> None:
    """
    Test intent parser
    """
    print("Testing intent parser...")
    
    test_cases = [
        "open notepad",
        "close chrome",
        "search Python tutorial",
        "go to youtube.com",
        "youtube music",
        "type Hello World",
        "create file test.txt",
        "read file test.txt",
        "remember I like dark mode",
        "who am I",
        "screenshot",
        "turn on lights",
        "how are you",
        "Create a presentation about AI trends"
    ]
    
    for test in test_cases:
        result = parse(test)
        print(f"'{test}' -> {result}")
    
    print("Intent parser test complete.")


if __name__ == "__main__":
    test()
