"""
Agent Executor Module
Route intents to appropriate control modules
"""

import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

from control import open_app, close_app, type_text, press_key, take_screenshot
from control import search_google, open_url, search_youtube, get_page_text, search_and_summarize
from control import create_file, read_file, write_file, list_folder, create_folder, delete_file
from brain import chat, remember, recall


def execute(parsed: Dict, history: Optional[List[dict]] = None) -> str:
    """
    Execute parsed intent
    
    Args:
        parsed (dict): Parsed intent with parameters
        history (list): Conversation history
        
    Returns:
        str: Execution result
    """
    intent = parsed.get('intent', 'ai_chat')
    
    try:
        # Open application
        if intent == 'open_app':
            app = parsed.get('app', '')
            return open_app(app)
        
        # Close application
        elif intent == 'close_app':
            app = parsed.get('app', '')
            return close_app(app)
        
        # Web search
        elif intent == 'web_search':
            query = parsed.get('query', '')
            return search_google(query)
        
        # Open URL
        elif intent == 'open_url':
            url = parsed.get('url', '')
            if not url.startswith('http'):
                url = f'https://{url}.com'
            return open_url(url)
        
        # YouTube
        elif intent == 'youtube':
            query = parsed.get('query', '')
            return search_youtube(query)
        
        # Type text
        elif intent == 'type_text':
            text = parsed.get('text', '')
            return type_text(text)
        
        # Create file
        elif intent == 'create_file':
            name = parsed.get('name', '')
            return create_file(name)
        
        # Read file
        elif intent == 'read_file':
            name = parsed.get('name', '')
            return read_file(name)
        
        # Remember
        elif intent == 'remember':
            text = parsed.get('text', '')
            # Extract key-value if format "key is value"
            if ' is ' in text:
                key, value = text.split(' is ', 1)
                remember(key.strip(), value.strip())
                return f"Remembered: {key.strip()} is {value.strip()}"
            else:
                remember('note', text)
                return f"Remembered: {text}"
        
        # Recall
        elif intent == 'recall':
            key = parsed.get('key', '')
            value = recall(key)
            if value:
                return f"{key}: {value}"
            else:
                return f"I don't remember anything about {key}"
        
        # Screenshot
        elif intent == 'screenshot':
            return take_screenshot()
        
        # Smart home
        elif intent == 'smart_home':
            action = parsed.get('action', '')
            entity = parsed.get('entity', '')
            return f"Smart home: {action} {entity} (not implemented yet)"
        
        # AI chat
        elif intent == 'ai_chat':
            message = parsed.get('task', '') if intent == 'plan' else str(parsed)
            response = chat(message, history or [])
            return response
        
        # Plan (complex multi-step)
        elif intent == 'plan':
            task = parsed.get('task', '')
            from agent.planner import run_task
            return run_task(task)
        
        else:
            return f"Unknown intent: {intent}"
            
    except Exception as e:
        logger.error(f"Error executing intent {intent}: {e}")
        return f"Error: {str(e)}"


def test() -> None:
    """
    Test executor
    """
    print("Testing executor...")
    
    test_intents = [
        {'intent': 'open_app', 'app': 'notepad'},
        {'intent': 'type_text', 'text': 'Test'},
        {'intent': 'close_app', 'app': 'notepad'},
        {'intent': 'create_file', 'name': 'test.txt'},
        {'intent': 'read_file', 'name': 'test.txt'},
        {'intent': 'delete_file', 'name': 'test.txt'},
        {'intent': 'ai_chat'},
    ]
    
    for intent in test_intents:
        result = execute(intent)
        print(f"{intent} -> {result}")
    
    print("Executor test complete.")


if __name__ == "__main__":
    test()
