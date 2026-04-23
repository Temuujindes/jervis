"""
Action Executor for JARVIS
Safe execution layer with confirmation for dangerous actions
"""

import logging
import os
from typing import Dict, Any, Optional, Callable
from pathlib import Path

from config import SAFE_MODE, REQUIRE_CONFIRMATION, DANGEROUS_ACTIONS, ALLOWED_DIRECTORIES

logger = logging.getLogger(__name__)


class ActionExecutor:
    """
    Executes actions with safety checks and confirmations
    """
    
    def __init__(self):
        """
        Initialize action executor
        """
        self.safe_mode = SAFE_MODE
        self.require_confirmation = REQUIRE_CONFIRMATION
        self.dangerous_actions = DANGEROUS_ACTIONS
        self.allowed_directories = [Path(d).resolve() for d in ALLOWED_DIRECTORIES]
        
        logger.info(f"Action executor initialized (safe_mode: {self.safe_mode})")
    
    def execute(self, action: Dict[str, Any], confirm_callback: Optional[Callable] = None) -> Dict[str, Any]:
        """
        Execute action with safety checks
        
        Args:
            action (Dict): Action to execute
            confirm_callback (Optional[Callable]): Callback for confirmation
            
        Returns:
            Dict: Execution result
        """
        action_type = action.get("action", "")
        parameters = action.get("parameters", {})
        
        logger.info(f"Executing action: {action_type}")
        
        # Check if action is dangerous
        if self._is_dangerous_action(action):
            if self.require_confirmation:
                if confirm_callback:
                    confirmed = confirm_callback(action)
                    if not confirmed:
                        return {
                            "status": "cancelled",
                            "message": "Action cancelled by user"
                        }
                else:
                    return {
                        "status": "requires_confirmation",
                        "message": "Action requires confirmation",
                        "action": action
                    }
        
        # Execute action based on type
        try:
            if action_type == "open_app":
                return self._execute_open_app(parameters)
            elif action_type == "web_search":
                return self._execute_web_search(parameters)
            elif action_type == "navigate":
                return self._execute_navigate(parameters)
            elif action_type == "desktop_control":
                return self._execute_desktop_control(parameters)
            elif action_type == "file_operation":
                return self._execute_file_operation(parameters)
            elif action_type == "system_command":
                return self._execute_system_command(parameters)
            else:
                return {
                    "status": "unknown_action",
                    "message": f"Unknown action type: {action_type}"
                }
        except Exception as e:
            logger.error(f"Error executing action: {e}")
            return {
                "status": "error",
                "message": f"Error executing action: {str(e)}"
            }
    
    def _is_dangerous_action(self, action: Dict[str, Any]) -> bool:
        """
        Check if action is dangerous
        
        Args:
            action (Dict): Action to check
            
        Returns:
            bool: True if dangerous
        """
        action_str = str(action).lower()
        
        for dangerous in self.dangerous_actions:
            if dangerous in action_str:
                logger.warning(f"Dangerous action detected: {dangerous}")
                return True
        
        return False
    
    def _is_path_allowed(self, path: str) -> bool:
        """
        Check if path is in allowed directories
        
        Args:
            path (str): Path to check
            
        Returns:
            bool: True if allowed
        """
        if not self.safe_mode:
            return True
        
        try:
            path_obj = Path(path).resolve()
            
            for allowed_dir in self.allowed_directories:
                try:
                    path_obj.relative_to(allowed_dir)
                    return True
                except ValueError:
                    continue
            
            logger.warning(f"Path not in allowed directories: {path}")
            return False
        except Exception as e:
            logger.error(f"Error checking path: {e}")
            return False
    
    def _execute_open_app(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute open app action
        
        Args:
            parameters (Dict): Action parameters
            
        Returns:
            Dict: Execution result
        """
        # Safe to open applications
        return {
            "status": "success",
            "message": f"Open app action: {parameters}"
        }
    
    def _execute_web_search(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute web search action
        
        Args:
            parameters (Dict): Action parameters
            
        Returns:
            Dict: Execution result
        """
        # Safe to search web
        return {
            "status": "success",
            "message": f"Web search action: {parameters}"
        }
    
    def _execute_navigate(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute navigate action
        
        Args:
            parameters (Dict): Action parameters
            
        Returns:
            Dict: Execution result
        """
        # Safe to navigate
        return {
            "status": "success",
            "message": f"Navigate action: {parameters}"
        }
    
    def _execute_desktop_control(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute desktop control action
        
        Args:
            parameters (Dict): Action parameters
            
        Returns:
            Dict: Execution result
        """
        # Desktop control is generally safe
        return {
            "status": "success",
            "message": f"Desktop control action: {parameters}"
        }
    
    def _execute_file_operation(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute file operation action
        
        Args:
            parameters (Dict): Action parameters
            
        Returns:
            Dict: Execution result
        """
        # Check if path is allowed
        target = parameters.get("target", "")
        if target and self.safe_mode:
            if not self._is_path_allowed(target):
                return {
                    "status": "denied",
                    "message": f"Path not allowed: {target}"
                }
        
        # Check for delete operations
        if "delete" in str(parameters).lower():
            if self.require_confirmation:
                return {
                    "status": "requires_confirmation",
                    "message": "Delete operation requires confirmation"
                }
        
        return {
            "status": "success",
            "message": f"File operation action: {parameters}"
        }
    
    def _execute_system_command(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute system command action
        
        Args:
            parameters (Dict): Action parameters
            
        Returns:
            Dict: Execution result
        """
        command = parameters.get("command", "")
        
        # System commands always require confirmation
        if self.require_confirmation:
            return {
                "status": "requires_confirmation",
                "message": f"System command requires confirmation: {command}"
            }
        
        return {
            "status": "success",
            "message": f"System command action: {parameters}"
        }
    
    def add_allowed_directory(self, directory: str):
        """
        Add directory to allowed list
        
        Args:
            directory (str): Directory path
        """
        self.allowed_directories.append(Path(directory).resolve())
        logger.info(f"Added allowed directory: {directory}")
    
    def remove_allowed_directory(self, directory: str):
        """
        Remove directory from allowed list
        
        Args:
            directory (str): Directory path
        """
        dir_path = Path(directory).resolve()
        if dir_path in self.allowed_directories:
            self.allowed_directories.remove(dir_path)
            logger.info(f"Removed allowed directory: {directory}")
