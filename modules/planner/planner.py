"""
Planner - JARVIS v4.0 Refactor
Simplified task planner
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class Planner:
    """
    Simplified task planner
    
    Creates execution plans for complex tasks
    """
    
    def __init__(self, llm_client, config):
        """
        Initialize planner
        
        Args:
            llm_client: LLM client instance
            config: Execution configuration
        """
        self.llm_client = llm_client
        self.config = config
        self._max_iterations = config.max_planning_iterations
        logger.info("Planner initialized")
    
    async def create_plan(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create execution plan for task
        
        Args:
            task: Task description
            context: Context from memory
            
        Returns:
            Plan with steps
        """
        # Simple tasks don't need planning
        if self._is_simple_task(task):
            return {
                "task": task,
                "steps": [{"id": 1, "action": "ai_chat", "params": task}],
                "iterations": 0
            }
        
        # Use LLM to create plan
        plan = await self._create_llm_plan(task, context)
        
        return plan
    
    def _is_simple_task(self, task: str) -> bool:
        """
        Check if task is simple (no planning needed)
        
        Args:
            task: Task description
            
        Returns:
            True if simple task
        """
        simple_keywords = ["open", "close", "search", "youtube", "type", "screenshot"]
        task_lower = task.lower()
        return any(keyword in task_lower for keyword in simple_keywords)
    
    async def _create_llm_plan(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create plan using LLM
        
        Args:
            task: Task description
            context: Context from memory
            
        Returns:
            Plan with steps
        """
        system_prompt = """You are JARVIS task planner. Break down tasks into steps.

Output JSON format:
{
  "task": "task description",
  "steps": [
    {"id": 1, "action": "action_name", "params": "parameters"},
    ...
  ]
}

Available actions: web_search, youtube, open_url, open_app, type_text, ai_chat"""
        
        try:
            response = await self.llm_client.chat(
                prompt=f"Task: {task}\nContext: {context}",
                system_prompt=system_prompt
            )
            
            if response.text:
                # Try to parse JSON
                try:
                    plan_data = json.loads(response.text)
                    return plan_data
                except json.JSONDecodeError:
                    logger.warning("Failed to parse plan JSON, using fallback")
                    return self._fallback_plan(task)
            
            return self._fallback_plan(task)
        
        except Exception as e:
            logger.error(f"Error creating LLM plan: {e}")
            return self._fallback_plan(task)
    
    def _fallback_plan(self, task: str) -> Dict[str, Any]:
        """
        Fallback plan when LLM fails
        
        Args:
            task: Task description
            
        Returns:
            Simple plan
        """
        return {
            "task": task,
            "steps": [{"id": 1, "action": "ai_chat", "params": task}],
            "iterations": 0
        }
    
    def validate_plan(self, plan: Dict[str, Any]) -> bool:
        """
        Validate plan structure
        
        Args:
            plan: Plan to validate
            
        Returns:
            True if valid
        """
        if not isinstance(plan, dict):
            return False
        
        if "steps" not in plan:
            return False
        
        if not isinstance(plan["steps"], list):
            return False
        
        if len(plan["steps"]) == 0:
            return False
        
        return True
