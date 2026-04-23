"""
Executor - JARVIS v4.0 Refactor
Simplified task executor with timeout and error handling
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, Any, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class Executor:
    """
    Simplified task executor
    
    Executes plan steps with timeout and error handling
    """
    
    def __init__(self, config):
        """
        Initialize executor
        
        Args:
            config: Execution configuration
        """
        self.config = config
        self._action_executor = None
        logger.info("Executor initialized")
    
    async def execute(self, plan: Dict[str, Any]) -> str:
        """
        Execute plan
        
        Args:
            plan: Plan with steps
            
        Returns:
            Execution result
        """
        if not plan or "steps" not in plan:
            return "Invalid plan"
        
        steps = plan["steps"]
        results = []
        
        for step in steps:
            try:
                result = await self._execute_step(step)
                results.append(result)
            except Exception as e:
                logger.error(f"Error executing step: {e}")
                results.append(f"Error: {str(e)}")
        
        return "\n".join(results)
    
    async def _execute_step(self, step: Dict[str, Any]) -> str:
        """
        Execute single step with timeout
        
        Args:
            step: Step to execute
            
        Returns:
            Step result
        """
        action = step.get("action", "")
        params = step.get("params", {})
        
        # Handle string params (backward compatibility)
        if isinstance(params, str):
            params = {"query": params}
        
        try:
            # Execute with timeout
            result = await asyncio.wait_for(
                self._run_action(action, params),
                timeout=self.config.action_timeout
            )
            return result
        except asyncio.TimeoutError:
            logger.warning(f"Action timeout: {action}")
            return f"Action timeout: {action}"
        except Exception as e:
            logger.error(f"Action error: {e}")
            return f"Action error: {str(e)}"
    
    async def _run_action(self, action: str, params: Any) -> str:
        """
        Run action
        
        Args:
            action: Action name
            params: Action parameters
            
        Returns:
            Action result
        """
        # Import action executor lazily
        if not self._action_executor:
            try:
                from modules.executor.action_executor import ActionExecutor
                self._action_executor = ActionExecutor()
            except ImportError:
                logger.warning("ActionExecutor not available")
                return f"Action not available: {action}"
        
        # Execute action
        try:
            if action == "ai_chat":
                return await self._ai_chat(params)
            else:
                # Format action for ActionExecutor (expects dict with "action" and "parameters")
                action_dict = {
                    "action": action,
                    "parameters": params
                }
                result = self._action_executor.execute(action_dict)
                # Return status message
                return result.get("message", f"Action {action} completed")
        except Exception as e:
            logger.error(f"Error running action: {e}")
            return f"Error: {str(e)}"
    
    async def _ai_chat(self, prompt: str) -> str:
        """
        AI chat action
        
        Args:
            prompt: Chat prompt
            
        Returns:
            AI response
        """
        try:
            from brain.ollama_client import chat
            response = chat(prompt)
            return response
        except Exception as e:
            logger.error(f"AI chat error: {e}")
            return f"AI chat error: {str(e)}"
