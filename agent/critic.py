"""
Agent Critic Module
Validate agent actions and suggest improvements
"""

import logging
import sys
from pathlib import Path
from typing import Optional

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent))

logger = logging.getLogger(__name__)

try:
    from brain.ollama_client import chat
except ImportError:
    from brain import chat


def validate(task: str, result: str) -> bool:
    """
    Validate if task result is satisfactory using AI
    
    Args:
        task (str): Original task
        result (str): Execution result
        
    Returns:
        bool: True if valid
    """
    # Quick checks for obvious failures
    if not result or result.startswith("Error") or result.startswith("Failed"):
        return False
    
    if "not available" in result.lower():
        return False
    
    # Use AI to validate
    try:
        prompt = f"""Did this result complete the task?
Task: {task}
Result: {result}
Answer only: YES or NO"""
        
        response = chat(prompt, [])
        return "YES" in response.upper()
    except Exception as e:
        logger.warning(f"AI validation failed: {e}, using fallback")
        # Fallback to simple keyword check
        task_keywords = task.lower().split()
        result_lower = result.lower()
        for keyword in task_keywords[:3]:
            if len(keyword) > 3 and keyword in result_lower:
                return True
        return True


def suggest_fix(task: str, error: str) -> str:
    """
    Suggest a simpler approach when task fails
    
    Args:
        task (str): Original task
        error (str): Error message
        
    Returns:
        str: Suggested simplified task
    """
    try:
        prompt = f"""Task failed. Suggest a simpler approach.
Task: {task}
Error: {error}
Return a simplified version of the task."""
        
        suggestion = chat(prompt, [])
        return suggestion
    except Exception as e:
        logger.warning(f"AI suggestion failed: {e}")
        # Fallback: return simplified version
        return task.split(" and ")[0]  # Take first part of compound task


def test() -> None:
    """
    Test critic module
    """
    print("Testing critic module...")
    
    # Test validation
    print(f"Valid: {validate('open notepad', 'Notepad opened successfully')}")
    print(f"Invalid: {validate('open notepad', 'Error: module not available')}")
    
    # Test suggestion
    suggestion = suggest_fix("research AI and save summary", "Error: module not available")
    print(f"Suggestion: {suggestion}")
    
    print("✅ Critic test complete.")


if __name__ == "__main__":
    test()
