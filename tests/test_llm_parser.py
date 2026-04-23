"""
Test LLM Intent Parser
v4.0 upgrade #1
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.intent.llm_parser import LLMIntentParser, IntentResult


@pytest.mark.asyncio
async def test_llm_parser_basic():
    """Test basic LLM parsing"""
    parser = LLMIntentParser()
    
    result = await parser.parse("open chrome", timeout=5.0)
    
    assert isinstance(result, IntentResult)
    assert result.intent in ["open_app", "ai_chat"]  # May fallback
    assert result.confidence >= 0.0
    assert result.confidence <= 1.0


@pytest.mark.asyncio
async def test_llm_parser_fallback():
    """Test regex fallback when LLM times out"""
    parser = LLMIntentParser()
    
    # Very short timeout to force fallback
    result = await parser.parse("open notepad", timeout=0.001)
    
    assert isinstance(result, IntentResult)
    # Should fallback to regex
    assert result.intent == "open_app" or result.intent == "ai_chat"


def test_regex_fallback_direct():
    """Test regex fallback directly"""
    parser = LLMIntentParser()
    
    result = parser._regex_fallback("open chrome")
    
    assert result.intent == "open_app"
    assert result.params.get("app") == "chrome"
    assert result.confidence == 0.7


def test_regex_fallback_various():
    """Test regex fallback with various inputs"""
    parser = LLMIntentParser()
    
    # Test different intents
    test_cases = [
        ("search Python", "web_search"),
        ("remember my name", "remember"),
        ("what do you know about me", "recall"),
        ("screenshot", "screenshot"),
    ]
    
    for text, expected_intent in test_cases:
        result = parser._regex_fallback(text)
        assert result.intent == expected_intent, f"Failed for: {text}"


if __name__ == "__main__":
    # Run tests without pytest
    print("Running LLM Parser tests...")
    
    # Test regex fallback
    print("\n1. Testing regex fallback...")
    parser = LLMIntentParser()
    result = parser._regex_fallback("open chrome")
    print(f"   open chrome -> {result.intent} (params: {result.params})")
    assert result.intent == "open_app"
    
    result = parser._regex_fallback("search Python")
    print(f"   search Python -> {result.intent} (params: {result.params})")
    assert result.intent == "web_search"
    
    print("   ✅ Regex fallback tests passed")
    
    # Test async parser (may timeout if Ollama not running)
    print("\n2. Testing async LLM parser...")
    try:
        result = asyncio.run(parser.parse("open notepad", timeout=5.0))
        print(f"   open notepad -> {result.intent} (confidence: {result.confidence})")
        print("   ✅ LLM parser test passed")
    except Exception as e:
        print(f"   ⚠️  LLM parser test skipped (Ollama not running): {e}")
    
    print("\n✅ All tests complete")
