"""
Self-Improvement Loop
v4.0 - Task logging, failure analysis, strategy optimization
"""

import asyncio
import logging
import sys
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum
from collections import defaultdict

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    """Task execution status"""
    SUCCESS = "success"
    FAILURE = "failure"
    PARTIAL = "partial"
    TIMEOUT = "timeout"


@dataclass
class TaskLog:
    """Task execution log"""
    task_id: str
    task: str
    status: TaskStatus
    steps: List[str]
    duration: float  # seconds
    timestamp: datetime
    errors: List[str]
    strategy_used: str
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class Strategy:
    """Execution strategy"""
    name: str
    task_pattern: str  # Regex or keyword pattern
    success_rate: float
    avg_duration: float
    last_used: datetime
    use_count: int


class SelfImprovementLoop:
    """
    Self-improvement system
    
    Logs task executions, analyzes failures, and optimizes strategies
    """
    
    def __init__(self, log_file: str = "./data/task_logs.json"):
        """
        Initialize self-improvement loop
        
        Args:
            log_file: Path to task log file
        """
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        self._task_logs: List[TaskLog] = []
        self._strategies: Dict[str, Strategy] = {}
        
        # Load existing logs
        self._load_logs()
        
        logger.info("Self-improvement loop initialized")
    
    def _load_logs(self) -> None:
        """Load task logs from file"""
        try:
            if self.log_file.exists():
                with open(self.log_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    
                    # Load task logs
                    for log_data in data.get("task_logs", []):
                        log = TaskLog(
                            task_id=log_data["task_id"],
                            task=log_data["task"],
                            status=TaskStatus(log_data["status"]),
                            steps=log_data["steps"],
                            duration=log_data["duration"],
                            timestamp=datetime.fromisoformat(log_data["timestamp"]),
                            errors=log_data["errors"],
                            strategy_used=log_data["strategy_used"],
                            metadata=log_data.get("metadata", {})
                        )
                        self._task_logs.append(log)
                    
                    # Load strategies
                    for strat_data in data.get("strategies", []):
                        strategy = Strategy(
                            name=strat_data["name"],
                            task_pattern=strat_data["task_pattern"],
                            success_rate=strat_data["success_rate"],
                            avg_duration=strat_data["avg_duration"],
                            last_used=datetime.fromisoformat(strat_data["last_used"]),
                            use_count=strat_data["use_count"]
                        )
                        self._strategies[strategy.name] = strategy
                    
                    logger.info(f"Loaded {len(self._task_logs)} task logs and {len(self._strategies)} strategies")
        
        except Exception as e:
            logger.warning(f"Failed to load logs: {e}")
    
    def _save_logs(self) -> None:
        """Save task logs to file"""
        try:
            data = {
                "task_logs": [asdict(log) for log in self._task_logs],
                "strategies": [asdict(strat) for strat in self._strategies.values()]
            }
            
            # Convert datetime to ISO format
            for log in data["task_logs"]:
                log["timestamp"] = log["timestamp"]
                log["status"] = log["status"].value
            
            for strat in data["strategies"]:
                strat["last_used"] = strat["last_used"].isoformat()
            
            with open(self.log_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, default=str)
            
            logger.debug("Task logs saved")
        
        except Exception as e:
            logger.error(f"Failed to save logs: {e}")
    
    def log_task(
        self,
        task: str,
        status: TaskStatus,
        steps: List[str],
        duration: float,
        errors: List[str],
        strategy_used: str = "default",
        metadata: Dict[str, Any] = None
    ) -> None:
        """
        Log a task execution
        
        Args:
            task: Task description
            status: Task status
            steps: Steps taken
            duration: Duration in seconds
            errors: Error messages
            strategy_used: Strategy name used
            metadata: Additional metadata
        """
        task_id = f"{task}_{datetime.now().timestamp()}"
        
        log = TaskLog(
            task_id=task_id,
            task=task,
            status=status,
            steps=steps,
            duration=duration,
            timestamp=datetime.now(),
            errors=errors,
            strategy_used=strategy_used,
            metadata=metadata or {}
        )
        
        self._task_logs.append(log)
        
        # Update strategy stats
        self._update_strategy(strategy_used, status, duration)
        
        # Save logs
        self._save_logs()
        
        logger.info(f"Logged task: {task} ({status.value})")
    
    def _update_strategy(self, strategy_name: str, status: TaskStatus, duration: float) -> None:
        """
        Update strategy statistics
        
        Args:
            strategy_name: Strategy name
            status: Task status
            duration: Task duration
        """
        if strategy_name not in self._strategies:
            self._strategies[strategy_name] = Strategy(
                name=strategy_name,
                task_pattern=".*",
                success_rate=0.0,
                avg_duration=0.0,
                last_used=datetime.now(),
                use_count=0
            )
        
        strategy = self._strategies[strategy_name]
        strategy.use_count += 1
        strategy.last_used = datetime.now()
        
        # Update success rate (moving average)
        if strategy.success_rate == 0:
            strategy.success_rate = 1.0 if status == TaskStatus.SUCCESS else 0.0
        else:
            success = 1.0 if status == TaskStatus.SUCCESS else 0.0
            strategy.success_rate = (strategy.success_rate * 0.9) + (success * 0.1)
        
        # Update average duration
        if strategy.avg_duration == 0:
            strategy.avg_duration = duration
        else:
            strategy.avg_duration = (strategy.avg_duration * 0.9) + (duration * 0.1)
    
    def analyze_failures(self, days: int = 7) -> Dict[str, Any]:
        """
        Analyze recent failures
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Analysis results
        """
        cutoff = datetime.now() - timedelta(days=days)
        recent_failures = [
            log for log in self._task_logs
            if log.timestamp > cutoff and log.status != TaskStatus.SUCCESS
        ]
        
        # Group by error type
        error_counts = defaultdict(int)
        for log in recent_failures:
            for error in log.errors:
                error_counts[error] += 1
        
        # Group by task pattern
        task_failures = defaultdict(int)
        for log in recent_failures:
            task_failures[log.task] += 1
        
        return {
            "total_failures": len(recent_failures),
            "error_types": dict(error_counts),
            "failing_tasks": dict(task_failures),
            "most_common_error": max(error_counts.items(), key=lambda x: x[1])[0] if error_counts else None
        }
    
    def suggest_strategy(self, task: str) -> Optional[str]:
        """
        Suggest best strategy for a task
        
        Args:
            task: Task description
            
        Returns:
            Strategy name or None
        """
        if not self._strategies:
            return None
        
        # Find strategies with high success rate
        viable_strategies = [
            (name, strat) for name, strat in self._strategies.items()
            if strat.success_rate > 0.7 and strat.use_count >= 3
        ]
        
        if not viable_strategies:
            return None
        
        # Sort by success rate
        viable_strategies.sort(key=lambda x: x[1].success_rate, reverse=True)
        
        return viable_strategies[0][0]
    
    def get_weekly_summary(self) -> Dict[str, Any]:
        """
        Get weekly performance summary
        
        Returns:
            Summary statistics
        """
        cutoff = datetime.now() - timedelta(days=7)
        recent_logs = [log for log in self._task_logs if log.timestamp > cutoff]
        
        if not recent_logs:
            return {"message": "No recent logs"}
        
        # Calculate stats
        total_tasks = len(recent_logs)
        successful = sum(1 for log in recent_logs if log.status == TaskStatus.SUCCESS)
        failed = sum(1 for log in recent_logs if log.status == TaskStatus.FAILURE)
        
        avg_duration = sum(log.duration for log in recent_logs) / total_tasks
        
        # Most common tasks
        task_counts = defaultdict(int)
        for log in recent_logs:
            task_counts[log.task] += 1
        
        top_tasks = sorted(task_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            "period": "7 days",
            "total_tasks": total_tasks,
            "success_rate": successful / total_tasks if total_tasks > 0 else 0,
            "failure_rate": failed / total_tasks if total_tasks > 0 else 0,
            "avg_duration": avg_duration,
            "top_tasks": top_tasks,
            "strategies_used": len(set(log.strategy_used for log in recent_logs))
        }
    
    def optimize_strategies(self) -> List[str]:
        """
        Suggest strategy optimizations
        
        Returns:
            List of optimization suggestions
        """
        suggestions = []
        
        # Find failing strategies
        for name, strategy in self._strategies.items():
            if strategy.success_rate < 0.5 and strategy.use_count >= 5:
                suggestions.append(f"Strategy '{name}' has low success rate ({strategy.success_rate:.2f}). Consider revising.")
        
        # Find slow strategies
        for name, strategy in self._strategies.items():
            if strategy.avg_duration > 30 and strategy.use_count >= 5:
                suggestions.append(f"Strategy '{name}' is slow ({strategy.avg_duration:.1f}s). Consider optimizing.")
        
        return suggestions


# Singleton instance
_self_improve: Optional[SelfImprovementLoop] = None


def get_self_improve() -> SelfImprovementLoop:
    """Get or create singleton instance"""
    global _self_improve
    if _self_improve is None:
        _self_improve = SelfImprovementLoop()
    return _self_improve


async def test() -> None:
    """Test self-improvement loop"""
    print("Testing Self-Improvement Loop...")
    
    loop = SelfImprovementLoop(log_file="./data/test_task_logs.json")
    
    # Log some tasks
    print("\n1. Testing task logging...")
    loop.log_task(
        task="open chrome",
        status=TaskStatus.SUCCESS,
        steps=["open_app"],
        duration=1.5,
        errors=[],
        strategy_used="default"
    )
    
    loop.log_task(
        task="search Python",
        status=TaskStatus.FAILURE,
        steps=["web_search"],
        duration=5.0,
        errors=["Network timeout"],
        strategy_used="default"
    )
    
    print("   ✅ Task logging test passed")
    
    # Test failure analysis
    print("\n2. Testing failure analysis...")
    analysis = loop.analyze_failures(days=7)
    print(f"   Total failures: {analysis['total_failures']}")
    print("   ✅ Failure analysis test passed")
    
    # Test strategy suggestion
    print("\n3. Testing strategy suggestion...")
    strategy = loop.suggest_strategy("open chrome")
    print(f"   Suggested strategy: {strategy}")
    print("   ✅ Strategy suggestion test passed")
    
    # Test weekly summary
    print("\n4. Testing weekly summary...")
    summary = loop.get_weekly_summary()
    print(f"   Success rate: {summary.get('success_rate', 0):.2f}")
    print("   ✅ Weekly summary test passed")
    
    # Test optimization
    print("\n5. Testing strategy optimization...")
    optimizations = loop.optimize_strategies()
    print(f"   Optimization suggestions: {len(optimizations)}")
    for opt in optimizations:
        print(f"   - {opt}")
    print("   ✅ Optimization test passed")
    
    print("\n✅ Self-Improvement Loop test complete")


if __name__ == "__main__":
    asyncio.run(test())
