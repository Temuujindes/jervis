"""
Status Routes
GET /jarvis/status - System status
"""

import logging
import sys
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import psutil

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/jarvis", tags=["status"])


class SystemInfo(BaseModel):
    """System info model"""
    cpu_percent: float
    memory_percent: float
    memory_available_gb: float
    disk_percent: float
    disk_free_gb: float


class ServicesInfo(BaseModel):
    """Services info model"""
    ollama: str
    vector_memory: str
    proactive_intelligence: str


class StatusResponse(BaseModel):
    """Status response model"""
    success: bool
    system: SystemInfo
    services: ServicesInfo
    version: str


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool
    error: str


@router.get("/status", response_model=StatusResponse)
async def get_status() -> StatusResponse:
    """
    Get system status
    
    Returns:
        System status information
    """
    try:
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=0.1)
        
        # Memory usage
        memory = psutil.virtual_memory()
        
        # Disk usage
        disk = psutil.disk_usage('/')
        
        # Check Ollama status
        ollama_online = False
        try:
            from brain.ollama_client import is_online
            ollama_online = is_online()
        except:
            pass
        
        return StatusResponse(
            success=True,
            system=SystemInfo(
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                memory_available_gb=memory.available / (1024**3),
                disk_percent=disk.percent,
                disk_free_gb=disk.free / (1024**3)
            ),
            services=ServicesInfo(
                ollama="online" if ollama_online else "offline",
                vector_memory="active",
                proactive_intelligence="active"
            ),
            version="4.0"
        )
        
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))
