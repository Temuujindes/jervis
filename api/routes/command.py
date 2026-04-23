"""
Command Routes
POST /jarvis/command - Execute JARVIS commands
"""

import logging
import sys
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/jarvis", tags=["command"])


class CommandRequest(BaseModel):
    """Command request model"""
    text: str


class CommandResponse(BaseModel):
    """Command response model"""
    success: bool
    result: str
    intent: str
    params: dict


@router.post("/command", response_model=CommandResponse)
async def execute_command(request: CommandRequest) -> CommandResponse:
    """
    Execute a JARVIS command
    
    Args:
        request: Command request with 'text' field
        
    Returns:
        Response with result
    """
    try:
        text = request.text
        
        # Import executor
        from agent.executor import execute
        from agent.intent_parser import parse
        
        # Parse intent
        parsed = parse(text)
        logger.info(f"API parsed intent: {parsed}")
        
        # Execute
        result = execute(parsed, [])
        
        return CommandResponse(
            success=True,
            result=result,
            intent=parsed.get("intent", ""),
            params=parsed.get("params", {})
        )
        
    except Exception as e:
        logger.error(f"Error executing command: {e}")
        raise HTTPException(status_code=500, detail=str(e))
