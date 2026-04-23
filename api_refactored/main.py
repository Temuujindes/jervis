"""
FastAPI Backend - JARVIS v4.0 Refactor
REST API with Brain controller
"""

import sys
from pathlib import Path
from contextlib import asynccontextmanager

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging

from core import Brain, get_brain
from core.config import get_config

logger = logging.getLogger(__name__)


# Request/Response models
class CommandRequest(BaseModel):
    text: str


class CommandResponse(BaseModel):
    response: str
    success: bool


class StatusResponse(BaseModel):
    status: str
    brain_initialized: bool
    modules: dict


class MemorySearchRequest(BaseModel):
    query: str
    limit: int = 5


class MemorySearchResponse(BaseModel):
    results: list
    count: int


# Global brain instance
_brain: Brain = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager"""
    global _brain
    # Startup
    logger.info("Initializing Brain...")
    _brain = get_brain()
    await _brain.initialize()
    logger.info("Brain initialized")
    yield
    # Shutdown
    logger.info("Shutting down Brain...")
    await _brain.shutdown()
    logger.info("Brain shutdown complete")


app = FastAPI(
    title="JARVIS v4.0 API",
    description="Refactored JARVIS AI Assistant API",
    version="4.0.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "JARVIS v4.0",
        "version": "4.0.0",
        "status": "online"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/command", response_model=CommandResponse)
async def command(request: CommandRequest):
    """
    Execute JARVIS command
    
    Args:
        request: Command request with text
        
    Returns:
        Command response
    """
    try:
        if not _brain:
            raise HTTPException(status_code=503, detail="Brain not initialized")
        
        response = await _brain.process_input(request.text, source="api")
        
        return CommandResponse(
            response=response,
            success=True
        )
    except Exception as e:
        logger.error(f"Command error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status", response_model=StatusResponse)
async def status():
    """
    Get system status
    
    Returns:
        System status
    """
    try:
        if not _brain:
            return StatusResponse(
                status="brain_not_initialized",
                brain_initialized=False,
                modules={}
            )
        
        brain_status = _brain.get_status()
        
        return StatusResponse(
            status="online",
            brain_initialized=brain_status["initialized"],
            modules=brain_status["modules"]
        )
    except Exception as e:
        logger.error(f"Status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/memory/search", response_model=MemorySearchResponse)
async def memory_search(request: MemorySearchRequest):
    """
    Search memory
    
    Args:
        request: Search request with query and limit
        
    Returns:
        Memory search results
    """
    try:
        if not _brain or not _brain._memory_system:
            raise HTTPException(status_code=503, detail="Memory system not available")
        
        results = await _brain._memory_system.search(request.query, limit=request.limit)
        
        return MemorySearchResponse(
            results=[{"content": item.content, "type": item.memory_type.value} for item in results],
            count=len(results)
        )
    except Exception as e:
        logger.error(f"Memory search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    config = get_config()
    uvicorn.run(
        app,
        host=config.api.host,
        port=config.api.port,
        log_level="info"
    )
