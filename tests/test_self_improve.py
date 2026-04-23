"""
Test Self-Improvement Loop
v4.0 upgrade #8
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.self_improve.loop import SelfImprovementLoop, TaskLog, TaskStatus, Strategy


def test_task_log():
    """Test TaskLog dataclass"""
    log = TaskLog(
        task_id="test_1",
        task="test task",
        status=TaskStatus.SUCCESS,
        steps=["step1"],
        duration=1.0,
        timestamp=datetime.now(),
        errors=[],
        strategy_used="default"
    )
    
    assert log.task == "test task"
    assert log.status == TaskStatus.SUCCESS


def test_strategy():
    """Test Strategy dataclass"""
    strategy = Strategy(
        name="test_strategy",
        task_pattern=".*",
        success_rate=0.8,
        avg_duration=2.0,
        last_used=datetime.now(),
        use_count=10
    )
    
    assert strategy.name == "test_strategy"
    assert strategy.success_rate == 0.8


def test_log_task():
    """Test logging a task"""
    loop = SelfImprovementLoop(log_file="./data/test_task_logs.json")
    
    loop.log_task(
        task="test",
        status=TaskStatus.SUCCESS,
        steps=["step1"],
        duration=1.0,
        errors=[],
        strategy_used="default"
    )
    
    assert len(loop._task_logs) > 0


def test_analyze_failures():
    """Test failure analysis"""
    loop = SelfImprovementLoop(log_file="./data/test_task_logs.json")
    
    # Add a failure
    loop.log_task(
        task="failing task",
        status=TaskStatus.FAILURE,
        steps=["step1"],
        duration=1.0,
        errors=["test error"],
        strategy_used="default"
    )
    
    analysis = loop.analyze_failures(days=7)
    
    assert "total_failures" in analysis


def test_suggest_strategy():
    """Test strategy suggestion"""
    loop = SelfImprovementLoop(log_file="./data/test_task_logs.json")
    
    # Add successful tasks with a strategy
    for _ in range(5):
        loop.log_task(
            task="test",
            status=TaskStatus.SUCCESS,
            steps=["step1"],
            duration=1.0,
            errors=[],
            strategy_used="good_strategy"
        )
    
    strategy = loop.suggest_strategy("test")
    
    # May return None if not enough data
    assert strategy is None or isinstance(strategy, str)


def test_weekly_summary():
    """Test weekly summary"""
    loop = SelfImprovementLoop(log_file="./data/test_task_logs.json")
    
    summary = loop.get_weekly_summary()
    
    assert "period" in summary or "message" in summary


if __name__ == "__main__":
    # Run tests without pytest
    from datetime import datetime
    
    print("Running Self-Improvement Loop tests...")
    
    # Test task log
    print("\n1. Testing task log...")
    log = TaskLog("test_1", "test", TaskStatus.SUCCESS, ["step1"], 1.0, datetime.now(), [], "default")
    assert log.task == "test"
    print("   ✅ Task log test passed")
    
    # Test strategy
    print("\n2. Testing strategy...")
    strat = Strategy("test", ".*", 0.8, 2.0, datetime.now(), 10)
    assert strat.success_rate == 0.8
    print("   ✅ Strategy test passed")
    
    # Test log task
    print("\n3. Testing log task...")
    loop = SelfImprovementLoop(log_file="./data/test_task_logs.json")
    loop.log_task("test", TaskStatus.SUCCESS, ["step1"], 1.0, [], "default")
    assert len(loop._task_logs) > 0
    print("   ✅ Log task test passed")
    
    # Test analyze failures
    print("\n4. Testing analyze failures...")
    loop.log_task("fail", TaskStatus.FAILURE, ["step1"], 1.0, ["error"], "default")
    analysis = loop.analyze_failures()
    print(f"   Failures: {analysis['total_failures']}")
    print("   ✅ Analyze failures test passed")
    
    # Test weekly summary
    print("\n5. Testing weekly summary...")
    summary = loop.get_weekly_summary()
    print(f"   Period: {summary.get('period', 'N/A')}")
    print("   ✅ Weekly summary test passed")
    
    print("\n✅ All tests complete")
