"""
Agent Planner Module
Multi-step planning for complex tasks
"""

import logging
import json
import sys
from pathlib import Path
from typing import List, Dict, Optional

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent))

logger = logging.getLogger(__name__)

try:
    from langgraph.graph import StateGraph, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False
    logger.warning("langgraph not available")

try:
    from brain.ollama_client import chat
except ImportError:
    from brain import chat


def create_plan(task: str) -> Dict:
    """
    Create a plan for the given task using AI
    
    Args:
        task (str): Task description
        
    Returns:
        dict: Plan with task and steps
    """
    planning_prompt = f"""
You are JARVIS task planner. Break the task into steps.
Use ONLY these actions:
  web_search    → params: search query string
  get_page_text → params: url to scrape
  open_url      → params: full url
  create_file   → params: filename.txt
  write_file    → params: filename.txt|content here
  read_file     → params: filename.txt
  open_app      → params: app name
  type_text     → params: text to type
  search_youtube→ params: search query
  take_screenshot→ params: none
  remember      → params: key=value
  ai_chat       → params: question for AI

Return ONLY valid JSON, no extra text:
{{
  "task": "original task description",
  "steps": [
    {{"id": 1, "action": "web_search", "params": "AI trends 2025"}},
    {{"id": 2, "action": "create_file", "params": "report.txt"}},
    {{"id": 3, "action": "write_file",  "params": "report.txt|content"}}
  ]
}}

Task: {task}
"""
    
    try:
        response = chat(planning_prompt, [])
        
        # Extract JSON from response (handle markdown code blocks and extra text)
        json_str = response.strip()
        
        # Try to find JSON object boundaries
        start_idx = json_str.find('{')
        end_idx = json_str.rfind('}')
        
        if start_idx != -1 and end_idx != -1:
            json_str = json_str[start_idx:end_idx + 1]
        
        # Remove markdown code blocks if present
        if '```json' in json_str:
            json_str = json_str.split('```json')[1].split('```')[0].strip()
        elif '```' in json_str:
            json_str = json_str.split('```')[1].split('```')[0].strip()
        
        plan = json.loads(json_str)
        logger.info(f"Plan created with {len(plan.get('steps', []))} steps")
        return plan
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse plan JSON: {e}")
        # Return simple fallback plan
        return {
            "task": task,
            "steps": [{"id": 1, "action": "ai_chat", "params": task}]
        }
    except Exception as e:
        logger.error(f"Error creating plan: {e}")
        return {
            "task": task,
            "steps": [{"id": 1, "action": "ai_chat", "params": task}]
        }


def execute_plan(plan: Dict) -> str:
    """
    Execute a plan step by step
    
    Args:
        plan (dict): Plan with steps
        
    Returns:
        str: Summary of results
    """
    from agent.executor import execute
    
    steps = plan.get('steps', [])
    results = []
    
    for step in steps:
        step_id = step.get('id', 0)
        action = step.get('action', 'ai_chat')
        params = step.get('params', '')
        
        logger.info(f"Step {step_id}: {action} with params: {params}")
        
        # Execute step
        parsed = {"intent": action, "params": params}
        result = execute(parsed, [])
        
        results.append(f"Step {step_id}: {action} - {result}")
    
    return "\n".join(results)


def run_task(task: str) -> str:
    """
    Run a complete task: plan → execute → validate
    
    Args:
        task (str): Task description
        
    Returns:
        str: Final result
    """
    from voice.tts import speak
    
    try:
        speak("Planning task, sir.")
        plan = create_plan(task)
        
        num_steps = len(plan.get('steps', []))
        speak(f"Executing {num_steps} steps.")
        
        result = execute_plan(plan)
        
        # Validate result (if critic available)
        try:
            from agent.critic import validate
            if not validate(task, result):
                from agent.critic import suggest_fix
                fix = suggest_fix(task, result)
                speak("Let me retry that.")
                plan = create_plan(fix)
                result = execute_plan(plan)
        except ImportError:
            pass  # Critic not available, skip validation
        
        speak("Task complete, sir.")
        return result
        
    except Exception as e:
        logger.error(f"Error running task: {e}")
        return f"Error: {str(e)}"


def test() -> None:
    """
    Test planner
    """
    print("Testing planner...")
    
    test_task = "search Python tutorial and save link to file"
    
    print(f"\nTask: {test_task}")
    plan = create_plan(test_task)
    print(f"Plan: {plan}")
    
    print("\n✅ Planner test complete.")


if __name__ == "__main__":
    test()
