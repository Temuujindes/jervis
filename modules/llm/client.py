"""
LLM Client - JARVIS v4.0 Refactor
Ollama client with caching, timeout, and retry logic
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.config import LLMConfig
from .cache import LLMMemoryCache

logger = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    """LLM response"""
    text: str
    cached: bool = False
    model: str = ""
    duration: float = 0.0


class LLMClient:
    """
    LLM client with caching and error handling
    """
    
    def __init__(self, config: LLMConfig):
        """
        Initialize LLM client
        
        Args:
            config: LLM configuration
        """
        self.config = config
        
        # Initialize cache if enabled
        self._cache: Optional[LLMMemoryCache] = None
        if config.cache_enabled:
            self._cache = LLMMemoryCache(ttl=config.cache_ttl)
        
        logger.info(f"LLM client initialized (model: {config.model})")
    
    async def chat(
        self,
        prompt: str,
        context: str = "",
        system_prompt: str = None
    ) -> LLMResponse:
        """
        Send chat request to LLM
        
        Args:
            prompt: User prompt
            context: Additional context
            system_prompt: System prompt
            
        Returns:
            LLM response
        """
        start_time = asyncio.get_event_loop().time()
        
        # Check cache first
        if self._cache:
            cached = self._cache.get(prompt, context)
            if cached:
                logger.debug("Cache hit for LLM request")
                return LLMResponse(
                    text=cached,
                    cached=True,
                    model=self.config.model,
                    duration=asyncio.get_event_loop().time() - start_time
                )
        
        # Make LLM request with retry logic
        response = await self._chat_with_retry(prompt, context, system_prompt)
        
        # Cache response
        if self._cache and response:
            self._cache.set(prompt, response, context)
        
        duration = asyncio.get_event_loop().time() - start_time
        
        return LLMResponse(
            text=response or "",
            cached=False,
            model=self.config.model,
            duration=duration
        )
    
    async def _chat_with_retry(
        self,
        prompt: str,
        context: str = "",
        system_prompt: str = None
    ) -> Optional[str]:
        """
        Chat with retry logic
        
        Args:
            prompt: User prompt
            context: Additional context
            system_prompt: System prompt
            
        Returns:
            LLM response or None
        """
        last_error = None
        
        for attempt in range(self.config.max_retries + 1):
            try:
                response = await self._make_request(prompt, context, system_prompt)
                if response:
                    return response
            
            except asyncio.TimeoutError:
                last_error = "Timeout"
                logger.warning(f"LLM request timeout (attempt {attempt + 1}/{self.config.max_retries})")
                if attempt < self.config.max_retries:
                    await asyncio.sleep(1)  # Wait before retry
            
            except Exception as e:
                last_error = str(e)
                logger.error(f"LLM request error: {e}")
                if attempt < self.config.max_retries:
                    await asyncio.sleep(1)
        
        logger.error(f"LLM request failed after {self.config.max_retries} retries: {last_error}")
        return None
    
    async def _make_request(
        self,
        prompt: str,
        context: str = "",
        system_prompt: str = None
    ) -> Optional[str]:
        """
        Make actual LLM request
        
        Args:
            prompt: User prompt
            context: Additional context
            system_prompt: System prompt
            
        Returns:
            LLM response or None
        """
        try:
            import aiohttp
            
            # Build messages
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            if context:
                messages.append({"role": "system", "content": f"Context: {context}"})
            
            messages.append({"role": "user", "content": prompt})
            
            # Make request with timeout
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.config.url,
                    json={
                        "model": self.config.model,
                        "messages": messages,
                        "stream": False
                    },
                    timeout=aiohttp.ClientTimeout(total=self.config.timeout)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("message", {}).get("content", "")
                    else:
                        logger.error(f"LLM request failed with status {response.status}")
                        return None
        
        except ImportError:
            logger.error("aiohttp not available")
            return None
        except Exception as e:
            logger.error(f"LLM request error: {e}")
            return None
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        if self._cache:
            return self._cache.get_stats()
        return {"cache_enabled": False}
    
    def clear_cache(self) -> None:
        """Clear cache"""
        if self._cache:
            self._cache.clear()
