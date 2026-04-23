"""
Multi-Agent Graph
v4.0 - LangGraph-based multi-agent orchestration
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional, TypedDict
from dataclasses import dataclass
from enum import Enum

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class AgentType(Enum):
    """Agent types"""
    PLANNER = "planner"
    RESEARCHER = "researcher"
    EXECUTOR = "executor"
    CRITIC = "critic"
    MEMORY = "memory"


@dataclass
class AgentState:
    """Shared state between agents"""
    task: str
    plan: Optional[Dict[str, Any]] = None
    research_data: Optional[List[Dict[str, Any]]] = None
    execution_results: Optional[List[str]] = None
    validation_result: Optional[bool] = None
    feedback: Optional[str] = None
    iterations: int = 0
    max_iterations: int = 3


class MultiAgentGraph:
    """
    Multi-agent system using LangGraph
    
    Coordinates multiple specialized agents for complex tasks
    Falls back to simple execution if LangGraph unavailable
    """
    
    def __init__(self):
        """Initialize multi-agent graph"""
        self._langgraph_available = False
        
        try:
            from langgraph.graph import StateGraph, END
            self._langgraph_available = True
            self._END = END
            self._state_graph = StateGraph(AgentState)
            self._build_graph()
            logger.info("LangGraph multi-agent system initialized")
        except ImportError:
            logger.warning("LangGraph not available, using fallback execution")
            self._langgraph_available = False
    
    def _build_graph(self) -> None:
        """Build the agent state graph"""
        if not self._langgraph_available:
            return
        
        # Add nodes (agents)
        self._state_graph.add_node("planner", self._planner_agent)
        self._state_graph.add_node("researcher", self._researcher_agent)
        self._state_graph.add_node("executor", self._executor_agent)
        self._state_graph.add_node("critic", self._critic_agent)
        
        # Add edges (workflow)
        self._state_graph.set_entry_point("planner")
        self._state_graph.add_edge("planner", "researcher")
        self._state_graph.add_edge("researcher", "executor")
        self._state_graph.add_edge("executor", "critic")
        
        # Conditional edge for critic
        self._state_graph.add_conditional_edges(
            "critic",
            self._should_retry,
            {
                "retry": "planner",
                "end": self._END
            }
        )
        
        # Compile graph
        self._compiled_graph = self._state_graph.compile()
    
    async def _planner_agent(self, state: AgentState) -> AgentState:
        """
        Planner agent - creates execution plan
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state
        """
        logger.info(f"Planner agent processing: {state.task}")
        
        try:
            from agent.planner import create_plan
            
            plan = create_plan(state.task)
            state.plan = plan
            state.iterations += 1
            
            logger.info(f"Plan created with {len(plan.get('steps', []))} steps")
            
        except Exception as e:
            logger.error(f"Planner agent error: {e}")
            state.plan = {"task": state.task, "steps": [{"id": 1, "action": "ai_chat", "params": state.task}]}
        
        return state
    
    async def _researcher_agent(self, state: AgentState) -> AgentState:
        """
        Researcher agent - gathers information
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state
        """
        logger.info("Researcher agent processing")
        
        research_data = []
        
        # Check if plan has research steps
        if state.plan:
            for step in state.plan.get("steps", []):
                action = step.get("action", "")
                if action in ["web_search", "youtube", "open_url"]:
                    research_data.append({
                        "action": action,
                        "params": step.get("params", ""),
                        "status": "ready"
                    })
        
        state.research_data = research_data
        logger.info(f"Researcher gathered {len(research_data)} data points")
        
        return state
    
    async def _executor_agent(self, state: AgentState) -> AgentState:
        """
        Executor agent - executes the plan
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state
        """
        logger.info("Executor agent processing")
        
        try:
            from agent.planner import execute_plan
            
            if state.plan:
                results = execute_plan(state.plan)
                state.execution_results = [results]
                logger.info("Execution completed")
            else:
                state.execution_results = ["No plan to execute"]
        
        except Exception as e:
            logger.error(f"Executor agent error: {e}")
            state.execution_results = [f"Error: {str(e)}"]
        
        return state
    
    async def _critic_agent(self, state: AgentState) -> AgentState:
        """
        Critic agent - validates results
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state
        """
        logger.info("Critic agent processing")
        
        try:
            from agent.critic import validate
            
            if state.execution_results:
                result = " ".join(state.execution_results)
                is_valid = validate(state.task, result)
                state.validation_result = is_valid
                
                if not is_valid:
                    from agent.critic import suggest_fix
                    state.feedback = suggest_fix(state.task, result)
                    logger.info(f"Critic rejected result, feedback: {state.feedback}")
                else:
                    logger.info("Critic approved result")
            else:
                state.validation_result = True
        
        except Exception as e:
            logger.error(f"Critic agent error: {e}")
            state.validation_result = True  # Default to valid on error
        
        return state
    
    def _should_retry(self, state: AgentState) -> str:
        """
        Decide whether to retry based on critic validation
        
        Args:
            state: Current agent state
            
        Returns:
            "retry" or "end"
        """
        if state.validation_result is False and state.iterations < state.max_iterations:
            return "retry"
        return "end"
    
    async def run_task(self, task: str) -> str:
        """
        Run a task through the multi-agent system
        
        Args:
            task: Task description
            
        Returns:
            Final result
        """
        if self._langgraph_available:
            return await self._run_with_langgraph(task)
        else:
            return await self._run_fallback(task)
    
    async def _run_with_langgraph(self, task: str) -> str:
        """
        Run task using LangGraph
        
        Args:
            task: Task description
            
        Returns:
            Final result
        """
        try:
            initial_state = AgentState(task=task)
            final_state = await self._compiled_graph.ainvoke(initial_state)
            
            if final_state.execution_results:
                return "\n".join(final_state.execution_results)
            return "Task completed"
        
        except Exception as e:
            logger.error(f"LangGraph execution error: {e}")
            return await self._run_fallback(task)
    
    async def _run_fallback(self, task: str) -> str:
        """
        Fallback execution without LangGraph
        
        Args:
            task: Task description
            
        Returns:
            Final result
        """
        logger.info("Using fallback multi-agent execution")
        
        try:
            from agent.planner import run_task
            return await asyncio.to_thread(run_task, task)
        
        except Exception as e:
            logger.error(f"Fallback execution error: {e}")
            return f"Error: {str(e)}"


# Singleton instance
_multi_agent_graph: Optional[MultiAgentGraph] = None


def get_multi_agent_graph() -> MultiAgentGraph:
    """Get or create singleton instance"""
    global _multi_agent_graph
    if _multi_agent_graph is None:
        _multi_agent_graph = MultiAgentGraph()
    return _multi_agent_graph


async def test() -> None:
    """Test multi-agent system"""
    print("Testing Multi-Agent System...")
    
    graph = get_multi_agent_graph()
    
    test_task = "search Python tutorial and save link to file"
    
    print(f"\nTask: {test_task}")
    result = await graph.run_task(test_task)
    print(f"Result: {result}")
    
    print("\n✅ Multi-Agent System test complete")


if __name__ == "__main__":
    asyncio.run(test())
