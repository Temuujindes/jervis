"""
Action Executor Module
Safe execution layer with confirmation for dangerous actions
v4.0 Refactor - Includes both ActionExecutor and simplified Executor
"""

from .action_executor import ActionExecutor
from .executor import Executor

__all__ = ['ActionExecutor', 'Executor']
