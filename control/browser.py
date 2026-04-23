"""
Browser Automation Module
webbrowser + requests + bs4 (lightweight, no memory issues)
"""

import webbrowser
import logging
from typing import Optional
import urllib.parse

logger = logging.getLogger(__name__)

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    logger.warning("requests not available")

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    logger.warning("beautifulsoup4 not available")


def search_google(query: str) -> str:
    """
    Search Google using default browser
    
    Args:
        query (str): Search query
        
    Returns:
        str: Status message
    """
    try:
        encoded_query = urllib.parse.quote(query)
        url = f"https://www.google.com/search?q={encoded_query}"
        webbrowser.open(url)
        logger.info(f"Opened Google search for: {query}")
        return f"Searching Google for: {query}"
    except Exception as e:
        logger.error(f"Error searching Google: {e}")
        return f"Failed to search: {str(e)}"


def open_url(url: str) -> str:
    """
    Open URL in default browser
    
    Args:
        url (str): URL to open
        
    Returns:
        str: Status message
    """
    try:
        # Add https if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        webbrowser.open(url)
        logger.info(f"Opened URL: {url}")
        return f"Opened: {url}"
    except Exception as e:
        logger.error(f"Error opening URL: {e}")
        return f"Failed to open URL: {str(e)}"


def search_youtube(query: str) -> str:
    """
    Search YouTube using default browser
    
    Args:
        query (str): Search query
        
    Returns:
        str: Status message
    """
    try:
        encoded_query = urllib.parse.quote(query)
        url = f"https://www.youtube.com/results?search_query={encoded_query}"
        webbrowser.open(url)
        logger.info(f"Opened YouTube search for: {query}")
        return f"Searching YouTube for: {query}"
    except Exception as e:
        logger.error(f"Error searching YouTube: {e}")
        return f"Failed to search YouTube: {str(e)}"


def get_page_text(url: str) -> str:
    """
    Get page text using requests + bs4
    
    Args:
        url (str): URL to scrape
        
    Returns:
        str: Page text
    """
    if not REQUESTS_AVAILABLE:
        return "requests not available"
    
    if not BS4_AVAILABLE:
        return "beautifulsoup4 not available"
    
    try:
        # Add https if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        # Limit to 2000 chars
        if len(text) > 2000:
            text = text[:2000] + "..."
        
        logger.info(f"Retrieved text from: {url}")
        return text
    except Exception as e:
        logger.error(f"Error getting page text: {e}")
        return f"Failed to get page text: {str(e)}"


def search_and_summarize(query: str) -> str:
    """
    Search Google, get first result, extract text, summarize with Ollama
    
    Args:
        query (str): Search query
        
    Returns:
        str: Summary
    """
    if not REQUESTS_AVAILABLE or not BS4_AVAILABLE:
        return "requests or beautifulsoup4 not available"
    
    try:
        # Search Google
        encoded_query = urllib.parse.quote(query)
        search_url = f"https://www.google.com/search?q={encoded_query}"
        
        # Get search results
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(search_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            return f"Failed to search: HTTP {response.status_code}"
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find first result link
        links = soup.find_all('a')
        first_link = None
        for link in links:
            href = link.get('href', '')
            if href.startswith('/url?q='):
                # Extract actual URL from Google redirect
                import re
                match = re.search(r'/url\?q=([^&]+)', href)
                if match:
                    first_link = match.group(1)
                    break
        
        if not first_link:
            return "No search results found"
        
        # Get text from first result
        page_text = get_page_text(first_link)
        
        if page_text.startswith("Failed"):
            return f"Could not extract content from first result"
        
        # Summarize with Ollama
        try:
            from brain import chat
            summary = chat(f"Summarize this text: {page_text}", [])
            return summary
        except Exception as e:
            logger.error(f"Error summarizing with Ollama: {e}")
            # Return first 500 chars of text as fallback
            return f"First result: {page_text[:500]}..."
            
    except Exception as e:
        logger.error(f"Error in search_and_summarize: {e}")
        return f"Failed to search and summarize: {str(e)}"


def test() -> None:
    """
    Test browser automation
    """
    print("Testing browser automation...")
    
    # Test search Google
    print(search_google("Python tutorial"))
    
    # Test open URL
    print(open_url("https://example.com"))
    
    # Test search YouTube
    print(search_youtube("Python programming"))
    
    # Test get page text
    if REQUESTS_AVAILABLE and BS4_AVAILABLE:
        print("\nTesting page text extraction...")
        text = get_page_text("https://example.com")
        print(f"Extracted {len(text)} characters")
    
    print("\nBrowser automation test complete.")


if __name__ == "__main__":
    test()
