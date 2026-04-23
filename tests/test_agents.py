"""
Test Multi-Agent System
v4.0 upgrade #5
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.agents.graph import MultiAgentGraph, AgentState, AgentType


@pytest.mark.asyncio
async def test_multi_agent_basic():
    """Test basic multi-agent execution"""
    graph = MultiAgentGraph()
    
    result = await graph.run_task("test task")
    
    assert isinstance(result, str)
    assert len(result) > 0


@pytest.mark.asyncio
async def test_agent_state():
    """Test agent state"""
    state = AgentState(task="test task")
    
    assert state.task == "test task"
    assert state.plan is None
    assert state.iterations == 0


@pytest.mark.asyncio
async def test_planner_agent():
    """Test planner agent"""
    graph = MultiAgentGraph()
    state = AgentState(task="search Python")
    
    updated_state = await graph._planner_agent(state)
    
    assert updated_state.plan is not None
    assert updated_state.iterations == 1


@pytest.mark.asyncio
async def test_researcher_agent():
    """Test researcher agent"""
    graph = MultiAgentGraph()
    state = AgentState(
        task="test",
        plan={"steps": [{"action": "web_search", "params": "test"}]}
    )
    
    updated_state = await graph._researcher_agent(state)
    
    assert updated_state.research_data is not None
    assert len(updated_state.research_data) > 0


@pytest.mark.asyncio
async def test_critic_agent():
    """Test critic agent"""
    graph = MultiAgentGraph()
    state = AgentState(
        task="test",
        execution_results=["test result"]
    )
    
    updated_state = await graph._critic_agent(state)
    
    assert updated_state.validation_result is not None


if __name__ == "__main__":
    # Run tests without pytest
    print("Running Multi-Agent System tests...")
    
    # Test agent state
    print("\n1. Testing agent state...")
    state = AgentState(task="test task")
    assert state.task == "test task"
    print("   ✅ Agent state test passed")
    
    # Test basic execution
    print("\n2. Testing basic execution...")
    async def test_basic():
        graph = MultiAgentGraph()
        result = await graph.run_task("test task")
        assert isinstance(result, str)
        print(f"   Result: {result[:100]}...")
        print("   ✅ Basic execution test passed")
    
    asyncio.run(test_basic())
    
    # Test planner agent
    print("\n3. Testing planner agent...")
    async def test_planner():
        graph = MultiAgentGraph()
        state = AgentState(task="search Python")
        updated = await graph._planner_agent(state)
        assert updated.plan is not None
        print(f"   Plan steps: {len(updated.plan.get('steps', []))}")
        print("   ✅ Planner agent test passed")
    
    asyncio.run(test_planner())
    
    print("\n✅ All tests complete")
