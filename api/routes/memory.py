"""
Memory Routes
POST /jarvis/memory - Store/retrieve memories
"""

import logging
import sys
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/jarvis", tags=["memory"])


class MemoryStoreRequest(BaseModel):
    """Memory store request model"""
    key: str
    value: str


class MemoryStoreResponse(BaseModel):
    """Memory store response model"""
    success: bool
    message: str


class MemoryRetrieveResponse(BaseModel):
    """Memory retrieve response model"""
    success: bool
    key: str
    value: str = None
    message: str = None


class MemoryListResponse(BaseModel):
    """Memory list response model"""
    success: bool
    count: int
    memories: list


@router.post("/memory", response_model=MemoryStoreResponse)
async def store_memory(request: MemoryStoreRequest) -> MemoryStoreResponse:
    """
    Store a memory
    
    Args:
        request: Memory request with 'key' and 'value' fields
        
    Returns:
        Response with success status
    """
    try:
        key = request.key
        value = request.value
        
        # Import memory functions
        from brain import remember
        
        remember(key, value)
        
        return MemoryStoreResponse(
            success=True,
            message=f"Remembered: {key} = {value}"
        )
        
    except Exception as e:
        logger.error(f"Error storing memory: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory/{key}", response_model=MemoryRetrieveResponse)
async def retrieve_memory(key: str) -> MemoryRetrieveResponse:
    """
    Retrieve a memory
    
    Args:
        key: Memory key
        
    Returns:
        Response with memory value
    """
    try:
        from brain import recall
        
        value = recall(key)
        
        if value:
            return MemoryRetrieveResponse(
                success=True,
                key=key,
                value=value
            )
        else:
            return MemoryRetrieveResponse(
                success=False,
                key=key,
                message=f"No memory found for key: {key}"
            )
        
    except Exception as e:
        logger.error(f"Error retrieving memory: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory", response_model=MemoryListResponse)
async def list_memories() -> MemoryListResponse:
    """
    List all memories
    
    Returns:
        Response with all memories
    """
    try:
        from brain import get_history
        
        history = get_history()
        
        return MemoryListResponse(
            success=True,
            count=len(history),
            memories=history
        )
        
    except Exception as e:
        logger.error(f"Error listing memories: {e}")
        raise HTTPException(status_code=500, detail=str(e))
