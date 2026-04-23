"""
Agent for JARVIS
Routes intents to appropriate tools and coordinates execution
"""

import logging
from typing import Dict, Any, Optional
from .intent_parser import IntentParser, IntentType

logger = logging.getLogger(__name__)


class Agent:
    """
    Agent that parses user input and routes to appropriate tools
    """
    
    def __init__(self, desktop_controller=None, browser_controller=None, file_controller=None):
        """
        Initialize agent with tool controllers
        
        Args:
            desktop_controller: Desktop control module
            browser_controller: Browser automation module
            file_controller: File operations module
        """
        self.intent_parser = IntentParser()
        self.desktop_controller = desktop_controller
        self.browser_controller = browser_controller
        self.file_controller = file_controller
        
        logger.info("Agent initialized")
    
    def process(self, user_input: str) -> Dict[str, Any]:
        """
        Process user input and route to appropriate tool
        
        Args:
            user_input (str): User input text
            
        Returns:
            Dict: Processing result with action and response
        """
        # Parse intent
        parsed = self.intent_parser.parse(user_input)
        intent = parsed["intent"]
        params = parsed["parameters"]
        
        logger.info(f"Processing intent: {intent.value}")
        
        # Route to appropriate tool
        try:
            if intent == IntentType.OPEN_APP:
                return self._handle_open_app(params)
            elif intent == IntentType.WEB_SEARCH:
                return self._handle_web_search(params)
            elif intent == IntentType.NAVIGATE_BROWSER:
                return self._handle_navigate_browser(params)
            elif intent == IntentType.DESKTOP_CONTROL:
                return self._handle_desktop_control(params)
            elif intent == IntentType.FILE_OPERATION:
                return self._handle_file_operation(params)
            elif intent == IntentType.SYSTEM_COMMAND:
                return self._handle_system_command(params)
            else:
                return {
                    "action": "conversation",
                    "response": None,
                    "needs_ai": True,
                    "original_input": user_input
                }
        except Exception as e:
            logger.error(f"Error processing intent: {e}")
            return {
                "action": "error",
                "response": f"Error processing request: {str(e)}",
                "original_input": user_input
            }
    
    def _handle_open_app(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle open app intent
        
        Args:
            params (Dict): Parameters
            
        Returns:
            Dict: Action result
        """
        if not self.desktop_controller:
            return {"action": "open_app", "response": "Desktop controller not available"}
        
        app_name = params.get("app_name", "")
        result = self.desktop_controller.open_application(app_name)
        
        return {
            "action": "open_app",
            "response": result,
            "parameters": params
        }
    
    def _handle_web_search(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle web search intent
        
        Args:
            params (Dict): Parameters
            
        Returns:
            Dict: Action result
        """
        if not self.browser_controller:
            return {"action": "web_search", "response": "Browser controller not available"}
        
        query = params.get("query", "")
        result = self.browser_controller.search(query)
        
        return {
            "action": "web_search",
            "response": result,
            "parameters": params
        }
    
    def _handle_navigate_browser(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle navigate browser intent
        
        Args:
            params (Dict): Parameters
            
        Returns:
            Dict: Action result
        """
        if not self.browser_controller:
            return {"action": "navigate", "response": "Browser controller not available"}
        
        url = params.get("url", "")
        # Add https:// if not present
        if not url.startswith("http"):
            url = f"https://{url}"
        
        result = self.browser_controller.navigate(url)
        
        return {
            "action": "navigate",
            "response": result,
            "parameters": params
        }
    
    def _handle_desktop_control(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle desktop control intent
        
        Args:
            params (Dict): Parameters
            
        Returns:
            Dict: Action result
        """
        if not self.desktop_controller:
            return {"action": "desktop_control", "response": "Desktop controller not available"}
        
        action = params.get("action", "")
        target = params.get("target", "")
        
        if action == "click":
            result = self.desktop_controller.click(target)
        elif action == "type":
            result = self.desktop_controller.type_text(target)
        elif action == "press":
            result = self.desktop_controller.press_key(target)
        else:
            result = f"Unknown desktop action: {action}"
        
        return {
            "action": "desktop_control",
            "response": result,
            "parameters": params
        }
    
    def _handle_file_operation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle file operation intent
        
        Args:
            params (Dict): Parameters
            
        Returns:
            Dict: Action result
        """
        if not self.file_controller:
            return {"action": "file_operation", "response": "File controller not available"}
        
        # Determine operation type from original input
        # This is simplified - in production, parse more carefully
        if "create" in params:
            result = self.file_controller.create(params.get("target", ""))
        elif "delete" in params:
            result = self.file_controller.delete(params.get("target", ""))
        elif "copy" in params:
            result = self.file_controller.copy(params.get("source", ""), params.get("destination", ""))
        else:
            result = "Unknown file operation"
        
        return {
            "action": "file_operation",
            "response": result,
            "parameters": params
        }
    
    def _handle_system_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle system command intent
        
        Args:
            params (Dict): Parameters
            
        Returns:
            Dict: Action result
        """
        command = params.get("command", "")
        
        if command == "shutdown":
            return {
                "action": "system_command",
                "response": "Shutdown command requires confirmation",
                "requires_confirmation": True,
                "parameters": params
            }
        elif command == "screenshot":
            if self.desktop_controller:
                result = self.desktop_controller.take_screenshot()
                return {
                    "action": "system_command",
                    "response": result,
                    "parameters": params
                }
        
        return {
            "action": "system_command",
            "response": f"System command: {command}",
            "parameters": params
        }
