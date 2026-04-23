"""
LLM Intent Parser
v4.0 - Ollama-based JSON intent classification
Replaces regex-based parsing with AI understanding
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Dict, Optional, Any
from dataclasses import dataclass

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

logger = logging.getLogger(__name__)


@dataclass
class IntentResult:
    """Structured intent parsing result"""
    intent: str
    params: Dict[str, Any]
    confidence: float
    raw_text: str


class LLMIntentParser:
    """
    LLM-based intent parser using Ollama
    
    Uses local LLM to classify user intent and extract parameters
    Falls back to regex if LLM is slow or unavailable
    """
    
    def __init__(self, ollama_url: str = "http://localhost:11434/api/chat", model: str = "llama3"):
        """
        Initialize LLM intent parser
        
        Args:
            ollama_url: Ollama API endpoint
            model: Ollama model name
        """
        self.ollama_url = ollama_url
        self.model = model
        self._fallback_enabled = True
        
        # Intent schema for LLM
        self._intent_schema = {
            "open_app": "Open an application (e.g., chrome, notepad)",
            "close_app": "Close an application",
            "web_search": "Search the web",
            "open_url": "Open a specific URL",
            "youtube": "Search YouTube",
            "type_text": "Type text into active window",
            "create_file": "Create a new file",
            "read_file": "Read a file",
            "write_file": "Write content to a file",
            "remember": "Store information in memory",
            "recall": "Retrieve information from memory",
            "screenshot": "Take a screenshot",
            "smart_home": "Control smart home devices",
            "plan": "Complex multi-step task",
            "ai_chat": "General AI conversation"
        }
    
    async def parse(self, text: str, timeout: float = 3.0) -> IntentResult:
        """
        Parse user text into intent using LLM
        
        Args:
            text: User input text
            timeout: Max time to wait for LLM response
            
        Returns:
            IntentResult with intent, params, and confidence
        """
        try:
            # Try LLM parsing with timeout
            result = await asyncio.wait_for(
                self._llm_parse(text),
                timeout=timeout
            )
            logger.info(f"LLM parsed intent: {result.intent} (confidence: {result.confidence})")
            return result
            
        except asyncio.TimeoutError:
            logger.warning(f"LLM parsing timed out, using fallback")
            if self._fallback_enabled:
                return self._regex_fallback(text)
            return IntentResult("ai_chat", {}, 0.0, text)
            
        except Exception as e:
            logger.error(f"LLM parsing failed: {e}, using fallback")
            if self._fallback_enabled:
                return self._regex_fallback(text)
            return IntentResult("ai_chat", {}, 0.0, text)
    
    async def _llm_parse(self, text: str) -> IntentResult:
        """
        Parse using Ollama LLM
        
        Args:
            text: User input
            
        Returns:
            IntentResult
        """
        import aiohttp
        
        # Build system prompt with intent schema
        schema_desc = "\n".join([f"- {k}: {v}" for k, v in self._intent_schema.items()])
        
        system_prompt = f"""You are JARVIS intent classifier. Classify user intent and extract parameters.

Available intents:
{schema_desc}

Return ONLY valid JSON in this exact format:
{{
  "intent": "intent_name",
  "params": {{"param_name": "value"}},
  "confidence": 0.95
}}

Rules:
- intent must be one of the available intents
- params should contain extracted values (app name, query, filename, etc.)
- confidence is 0.0 to 1.0 based on how certain you are
- Return NO extra text, only JSON
"""

        user_prompt = f"User said: {text}"
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "stream": False,
            "format": "json"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(self.ollama_url, json=payload, timeout=aiohttp.ClientTimeout(total=5.0)) as response:
                response.raise_for_status()
                data = await response.json()
                
                # Extract JSON from response
                content = data.get("message", {}).get("content", "{}")
                
                # Parse JSON
                try:
                    parsed = json.loads(content)
                    intent = parsed.get("intent", "ai_chat")
                    params = parsed.get("params", {})
                    confidence = parsed.get("confidence", 0.5)
                    
                    return IntentResult(intent, params, confidence, text)
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse LLM JSON response: {e}")
                    # Try to extract JSON from markdown
                    if "```json" in content:
                        content = content.split("```json")[1].split("```")[0].strip()
                        parsed = json.loads(content)
                        return IntentResult(
                            parsed.get("intent", "ai_chat"),
                            parsed.get("params", {}),
                            parsed.get("confidence", 0.5),
                            text
                        )
                    raise
    
    def _regex_fallback(self, text: str) -> IntentResult:
        """
        Fallback to regex-based parsing
        
        Args:
            text: User input
            
        Returns:
            IntentResult
        """
        import re
        text_lower = text.lower().strip()
        
        # Import existing regex patterns from agent/intent_parser
        patterns = {
            r'^(open|launch|start)\s+(.+)$': ('open_app', ['app']),
            r'^(close|kill|quit)\s+(.+)$': ('close_app', ['app']),
            r'^(search|google|bing)\s+(.+)$': ('web_search', ['query']),
            r'^(go to|open|navigate to)\s+(.+?)(?:\.com|\.org|\.net|\.io)?$': ('open_url', ['url']),
            r'^(youtube|play on youtube)\s+(.+)$': ('youtube', ['query']),
            r'^(type|write)\s+(.+)$': ('type_text', ['text']),
            r'^(create|make)\s+(?:file\s+)?(.+)$': ('create_file', ['name']),
            r'^(read|open)\s+(?:file\s+)?(.+)$': ('read_file', ['name']),
            r'^(remember|save)\s+(.+)$': ('remember', ['text']),
            r'^(recall|what is|who am i|what do you know about me|tell me about me)\s*(.+)?$': ('recall', ['key']),
            r'^(screenshot|take screenshot|screen capture)$': ('screenshot', []),
            r'^(turn on|turn off|toggle)\s+(.+)$': ('smart_home', ['action', 'entity']),
        }
        
        for pattern, (intent, param_names) in patterns.items():
            match = re.match(pattern, text_lower)
            if match:
                params = {}
                for i, param_name in enumerate(param_names):
                    if i + 1 < len(match.groups()) + 1:
                        params[param_name] = match.group(i + 1).strip()
                
                return IntentResult(intent, params, 0.7, text)
        
        # Plan trigger keywords
        plan_keywords = [
            "research and", "find and save", "search and write",
            "create a report", "make a presentation", "analyze and",
            "summarize and save", "look up and create",
            "find information about", "compile a list of"
        ]
        
        for keyword in plan_keywords:
            if keyword in text_lower:
                return IntentResult("plan", {"task": text}, 0.8, text)
        
        # Default to AI chat
        return IntentResult("ai_chat", {}, 0.5, text)
    
    def enable_fallback(self, enabled: bool = True) -> None:
        """Enable or disable regex fallback"""
        self._fallback_enabled = enabled


# Singleton instance
_llm_parser: Optional[LLMIntentParser] = None


def get_llm_parser() -> LLMIntentParser:
    """Get or create singleton LLM parser instance"""
    global _llm_parser
    if _llm_parser is None:
        try:
            from config import OLLAMA_URL, OLLAMA_MODEL
            ollama_url = OLLAMA_URL.replace("/api/chat", "/api/chat")
            _llm_parser = LLMIntentParser(ollama_url=ollama_url, model=OLLAMA_MODEL)
        except ImportError:
            _llm_parser = LLMIntentParser()
    return _llm_parser


async def parse_intent(text: str) -> IntentResult:
    """
    Convenience function to parse intent
    
    Args:
        text: User input text
        
    Returns:
        IntentResult
    """
    parser = get_llm_parser()
    return await parser.parse(text)


# Test function
async def test() -> None:
    """Test LLM intent parser"""
    print("Testing LLM Intent Parser...")
    
    parser = get_llm_parser()
    
    test_cases = [
        "open chrome",
        "search Python tutorial",
        "remember my name is Temuujin",
        "what do you know about me",
        "research AI trends and save summary",
        "take screenshot"
    ]
    
    for test in test_cases:
        result = await parser.parse(test)
        print(f"\nInput: {test}")
        print(f"Intent: {result.intent}")
        print(f"Params: {result.params}")
        print(f"Confidence: {result.confidence}")
    
    print("\n✅ LLM Intent Parser test complete")


if __name__ == "__main__":
    asyncio.run(test())
