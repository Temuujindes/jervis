"""
JARVIS v4.0 FastAPI Main
REST API and WebSocket platform
"""

import logging
import sys
from pathlib import Path
from contextlib import asynccontextmanager

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from typing import Dict

from api.routes import command, memory, status

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager"""
    # Startup
    logger.info("JARVIS API starting...")
    
    # Initialize modules
    try:
        from brain.vector_memory import init_memory
        init_memory()
        logger.info("Vector memory initialized")
    except Exception as e:
        logger.warning(f"Vector memory init failed: {e}")
    
    try:
        from modules.proactive.intelligence import get_proactive_intelligence
        pi = get_proactive_intelligence()
        # Don't auto-start proactive in API mode
        logger.info("Proactive intelligence ready")
    except Exception as e:
        logger.warning(f"Proactive intelligence init failed: {e}")
    
    yield
    
    # Shutdown
    logger.info("JARVIS API shutting down...")


# Create FastAPI app
app = FastAPI(
    title="JARVIS v4.0 API",
    description="Local AI Assistant API",
    version="4.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(command.router)
app.include_router(memory.router)
app.include_router(status.router)

# Mount static files for web UI
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/")
async def root() -> HTMLResponse:
    """Serve web UI"""
    index_file = static_dir / "index.html"
    if index_file.exists():
        with open(index_file, "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())
    return HTMLResponse("<h1>JARVIS v4.0 API</h1><p>Use /docs for API documentation</p>")


@app.get("/health")
async def health() -> Dict[str, str]:
    """Health check endpoint"""
    return {"status": "healthy", "version": "4.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
