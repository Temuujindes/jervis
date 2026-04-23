"""
Context Builder - JARVIS v4.0 Refactor
Builds context from memory for LLM
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, Any, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class ContextBuilder:
    """
    Builds context from memory for LLM
    """
    
    def __init__(self, memory_system):
        """
        Initialize context builder
        
        Args:
            memory_system: Memory system instance
        """
        self.memory_system = memory_system
        logger.info("Context builder initialized")
    
    async def build(self, user_input: str, intent: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build context from memory
        
        Args:
            user_input: User input
            intent: Parsed intent
            
        Returns:
            Context dictionary
        """
        context = {
            "user_input": user_input,
            "intent": intent,
            "identity": {},
            "episodic": [],
            "skills": [],
            "goals": []
        }
        
        if not self.memory_system:
            return context
        
        try:
            # Get identity context
            identity = await self.memory_system.get_identity_context()
            if identity:
                context["identity"] = identity
            
            # Get relevant episodic memories
            episodic = await self.memory_system.search_episodic(user_input, limit=3)
            context["episodic"] = episodic
            
            # Get relevant skills
            skills = await self.memory_system.search_skills(user_input, limit=3)
            context["skills"] = skills
            
            # Get active goals
            goals = await self.memory_system.get_active_goals(limit=3)
            context["goals"] = goals
        
        except Exception as e:
            logger.error(f"Error building context: {e}")
        
        return context
    
    def format_for_llm(self, context: Dict[str, Any]) -> str:
        """
        Format context for LLM
        
        Args:
            context: Context dictionary
            
        Returns:
            Formatted context string
        """
        parts = []
        
        # Identity
        if context.get("identity"):
            parts.append(f"User Profile: {context['identity']}")
        
        # Episodic memories
        if context.get("episodic"):
            parts.append("Recent Events:")
            for mem in context["episodic"][:3]:
                parts.append(f"  - {mem}")
        
        # Skills
        if context.get("skills"):
            parts.append("Relevant Skills:")
            for skill in context["skills"][:3]:
                parts.append(f"  - {skill}")
        
        # Goals
        if context.get("goals"):
            parts.append("Active Goals:")
            for goal in context["goals"][:3]:
                parts.append(f"  - {goal}")
        
        return "\n".join(parts)
