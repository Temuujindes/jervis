"""
Core Brain Controller - JARVIS v4.0 Refactor
Central controller coordinating all modules
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from .event_bus import EventBus, EventType, get_event_bus
from .config import Config, get_config

logger = logging.getLogger(__name__)


class Brain:
    """
    Central Brain controller
    
    Coordinates all modules through event bus
    Implements: Input → Parser → Context → Planner → Executor → Response
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize Brain controller
        
        Args:
            config: Configuration instance
        """
        self.config = config or get_config()
        self.event_bus = get_event_bus()
        
        self._initialized = False
        self._running = False
        
        # Module references (lazy loaded)
        self._intent_parser = None
        self._context_builder = None
        self._planner = None
        self._executor = None
        self._memory_system = None
        self._llm_client = None
        
        logger.info("Brain controller initialized")
    
    async def initialize(self) -> None:
        """Initialize all modules"""
        if self._initialized:
            return
        
        logger.info("Initializing Brain modules...")
        
        # Initialize LLM client
        await self._init_llm()
        
        # Initialize memory system
        await self._init_memory()
        
        # Initialize intent parser
        await self._init_intent_parser()
        
        # Initialize context builder
        await self._init_context_builder()
        
        # Initialize planner
        await self._init_planner()
        
        # Initialize executor
        await self._init_executor()
        
        self._initialized = True
        
        # Publish startup event
        await self.event_bus.publish(
            EventType.SYSTEM_STARTUP,
            {"timestamp": datetime.now().isoformat()},
            source="brain"
        )
        
        logger.info("Brain initialization complete")
    
    async def _init_llm(self) -> None:
        """Initialize LLM client with caching"""
        try:
            from modules.llm.client import LLMClient
            self._llm_client = LLMClient(self.config.llm)
            logger.info("LLM client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize LLM client: {e}")
    
    async def _init_memory(self) -> None:
        """Initialize memory system"""
        try:
            from modules.memory.system import MemorySystem
            self._memory_system = MemorySystem(self.config.memory)
            await self._memory_system.initialize()
            logger.info("Memory system initialized")
        except Exception as e:
            logger.error(f"Failed to initialize memory system: {e}")
    
    async def _init_intent_parser(self) -> None:
        """Initialize intent parser"""
        try:
            from modules.intent.parser import IntentParser
            self._intent_parser = IntentParser(self._llm_client, self.config.execution)
            logger.info("Intent parser initialized")
        except Exception as e:
            logger.error(f"Failed to initialize intent parser: {e}")
    
    async def _init_context_builder(self) -> None:
        """Initialize context builder"""
        try:
            from modules.context.builder import ContextBuilder
            self._context_builder = ContextBuilder(self._memory_system)
            logger.info("Context builder initialized")
        except Exception as e:
            logger.error(f"Failed to initialize context builder: {e}")
    
    async def _init_planner(self) -> None:
        """Initialize planner"""
        try:
            from modules.planner.planner import Planner
            self._planner = Planner(self._llm_client, self.config.execution)
            logger.info("Planner initialized")
        except Exception as e:
            logger.error(f"Failed to initialize planner: {e}")
    
    async def _init_executor(self) -> None:
        """Initialize executor"""
        try:
            from modules.executor.executor import Executor
            self._executor = Executor(self.config.execution)
            logger.info("Executor initialized")
        except Exception as e:
            logger.error(f"Failed to initialize executor: {e}")
    
    async def process_input(self, user_input: str, source: str = "unknown") -> str:
        """
        Process user input through the execution pipeline
        
        Args:
            user_input: User input text
            source: Source of input (gui, telegram, api)
            
        Returns:
            Response string
        """
        try:
            # Publish input received event
            await self.event_bus.publish(
                EventType.INPUT_RECEIVED,
                {"input": user_input, "source": source},
                source=source
            )
            
            # Step 1: Parse intent
            intent = await self._parse_intent(user_input)
            
            # Step 2: Build context
            context = await self._build_context(user_input, intent)
            
            # Step 3: Create plan (if complex task)
            plan = await self._create_plan(user_input, intent, context)
            
            # Step 4: Execute plan
            result = await self._execute_plan(plan, intent)
            
            # Step 5: Generate response
            response = await self._generate_response(user_input, result, intent)
            
            # Publish response ready event
            await self.event_bus.publish(
                EventType.RESPONSE_READY,
                {"response": response, "source": source},
                source="brain"
            )
            
            return response
        
        except Exception as e:
            logger.error(f"Error processing input: {e}")
            await self.event_bus.publish(
                EventType.ERROR_OCCURRED,
                {"error": str(e), "input": user_input},
                source="brain"
            )
            return f"Error: {str(e)}"
    
    async def _parse_intent(self, user_input: str) -> Dict[str, Any]:
        """Parse user input into intent"""
        if not self._intent_parser:
            return {"intent": "unknown", "params": {}}
        
        try:
            intent = await self._intent_parser.parse(user_input)
            await self.event_bus.publish(
                EventType.INPUT_PARSED,
                {"intent": intent},
                source="brain"
            )
            return intent
        except Exception as e:
            logger.error(f"Error parsing intent: {e}")
            return {"intent": "unknown", "params": {}}
    
    async def _build_context(self, user_input: str, intent: Dict[str, Any]) -> Dict[str, Any]:
        """Build context from memory"""
        if not self._context_builder:
            return {}
        
        try:
            context = await self._context_builder.build(user_input, intent)
            await self.event_bus.publish(
                EventType.CONTEXT_BUILT,
                {"context": context},
                source="brain"
            )
            return context
        except Exception as e:
            logger.error(f"Error building context: {e}")
            return {}
    
    async def _create_plan(self, user_input: str, intent: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Create execution plan"""
        # Simple intents don't need planning
        if intent.get("intent") in ["open_app", "web_search", "youtube", "type_text"]:
            return {"steps": [{"action": intent.get("intent"), "params": intent.get("params", {})}]}
        
        if not self._planner:
            return {"steps": [{"action": "ai_chat", "params": user_input}]}
        
        try:
            plan = await self._planner.create_plan(user_input, context)
            await self.event_bus.publish(
                EventType.PLAN_CREATED,
                {"plan": plan},
                source="brain"
            )
            return plan
        except Exception as e:
            logger.error(f"Error creating plan: {e}")
            return {"steps": [{"action": "ai_chat", "params": user_input}]}
    
    async def _execute_plan(self, plan: Dict[str, Any], intent: Dict[str, Any]) -> str:
        """Execute plan"""
        if not self._executor:
            return "Executor not available"
        
        try:
            result = await self._executor.execute(plan)
            await self.event_bus.publish(
                EventType.PLAN_EXECUTED,
                {"result": result},
                source="brain"
            )
            return result
        except Exception as e:
            logger.error(f"Error executing plan: {e}")
            await self.event_bus.publish(
                EventType.PLAN_FAILED,
                {"error": str(e)},
                source="brain"
            )
            return f"Execution failed: {str(e)}"
    
    async def _generate_response(self, user_input: str, result: str, intent: Dict[str, Any]) -> str:
        """Generate response"""
        # For simple actions, return result directly
        if intent.get("intent") in ["open_app", "web_search", "youtube"]:
            return result
        
        # For AI chat, result is already the response
        if result:
            return result
        
        # Fallback
        return f"Processed: {user_input}"
    
    async def shutdown(self) -> None:
        """Shutdown Brain and all modules"""
        logger.info("Shutting down Brain...")
        
        await self.event_bus.publish(
            EventType.SYSTEM_SHUTDOWN,
            {"timestamp": datetime.now().isoformat()},
            source="brain"
        )
        
        # Shutdown memory system
        if self._memory_system:
            await self._memory_system.shutdown()
        
        self._running = False
        logger.info("Brain shutdown complete")
    
    def get_status(self) -> Dict[str, Any]:
        """Get Brain status"""
        return {
            "initialized": self._initialized,
            "running": self._running,
            "modules": {
                "llm": self._llm_client is not None,
                "memory": self._memory_system is not None,
                "intent_parser": self._intent_parser is not None,
                "context_builder": self._context_builder is not None,
                "planner": self._planner is not None,
                "executor": self._executor is not None
            }
        }


# Singleton instance
_brain: Optional[Brain] = None


def get_brain() -> Brain:
    """Get or create singleton instance"""
    global _brain
    if _brain is None:
        _brain = Brain()
    return _brain
