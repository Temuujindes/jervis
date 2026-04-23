"""
Browser Controller for JARVIS
Handles web browsing and automation using Playwright
"""

import logging
from typing import Optional, Dict, Any
import webbrowser

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

from config import BROWSER_AUTOMATION_ENABLED, BROWSER_HEADLESS, BROWSER_TIMEOUT

logger = logging.getLogger(__name__)


class BrowserController:
    """
    Controls web browser operations using Playwright
    """
    
    def __init__(self):
        """
        Initialize browser controller
        """
        self.enabled = BROWSER_AUTOMATION_ENABLED
        self.headless = BROWSER_HEADLESS
        self.timeout = BROWSER_TIMEOUT
        self.browser = None
        self.page = None
        self.playwright = None
        
        logger.info(f"Browser controller initialized (enabled: {self.enabled})")
    
    def _start_browser(self):
        """
        Start browser instance
        """
        if not PLAYWRIGHT_AVAILABLE:
            logger.warning("Playwright not available")
            return False
        
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=self.headless)
            self.page = self.browser.new_page()
            self.page.set_default_timeout(self.timeout)
            logger.info("Browser started")
            return True
        except Exception as e:
            logger.error(f"Error starting browser: {e}")
            return False
    
    def _stop_browser(self):
        """
        Stop browser instance
        """
        if self.browser:
            try:
                self.browser.close()
            except:
                pass
        if self.playwright:
            try:
                self.playwright.stop()
            except:
                pass
        self.browser = None
        self.page = None
        self.playwright = None
        logger.info("Browser stopped")
    
    def navigate(self, url: str) -> str:
        """
        Navigate to a URL
        
        Args:
            url (str): URL to navigate to
            
        Returns:
            str: Result message
        """
        if not self.enabled:
            # Fallback to system browser
            try:
                webbrowser.open(url)
                return f"Opened {url} in default browser"
            except Exception as e:
                logger.error(f"Error opening URL: {e}")
                return f"Error opening URL: {str(e)}"
        
        try:
            if not self.browser:
                if not self._start_browser():
                    return "Failed to start browser"
            
            self.page.goto(url)
            return f"Navigated to {url}"
        except Exception as e:
            logger.error(f"Error navigating: {e}")
            return f"Error navigating to {url}: {str(e)}"
    
    def search(self, query: str) -> str:
        """
        Perform a web search
        
        Args:
            query (str): Search query
            
        Returns:
            str: Result message
        """
        search_url = f"https://www.google.com/search?q={query}"
        return self.navigate(search_url)
    
    def click(self, selector: str) -> str:
        """
        Click an element on the page
        
        Args:
            selector (str): CSS selector of element
            
        Returns:
            str: Result message
        """
        if not self.enabled or not self.page:
            return "Browser not available"
        
        try:
            self.page.click(selector)
            return f"Clicked element: {selector}"
        except Exception as e:
            logger.error(f"Error clicking: {e}")
            return f"Error clicking {selector}: {str(e)}"
    
    def fill(self, selector: str, text: str) -> str:
        """
        Fill a form field
        
        Args:
            selector (str): CSS selector of field
            text (str): Text to fill
            
        Returns:
            str: Result message
        """
        if not self.enabled or not self.page:
            return "Browser not available"
        
        try:
            self.page.fill(selector, text)
            return f"Filled {selector} with text"
        except Exception as e:
            logger.error(f"Error filling: {e}")
            return f"Error filling {selector}: {str(e)}"
    
    def get_text(self, selector: str) -> Optional[str]:
        """
        Get text from an element
        
        Args:
            selector (str): CSS selector of element
            
        Returns:
            Optional[str]: Element text
        """
        if not self.enabled or not self.page:
            return None
        
        try:
            element = self.page.query_selector(selector)
            if element:
                return element.text_content()
            return None
        except Exception as e:
            logger.error(f"Error getting text: {e}")
            return None
    
    def get_page_title(self) -> str:
        """
        Get current page title
        
        Returns:
            str: Page title
        """
        if not self.enabled or not self.page:
            return "Browser not available"
        
        try:
            return self.page.title()
        except Exception as e:
            logger.error(f"Error getting title: {e}")
            return "Error getting title"
    
    def screenshot(self, path: str) -> str:
        """
        Take a screenshot of the current page
        
        Args:
            path (str): Path to save screenshot
            
        Returns:
            str: Result message
        """
        if not self.enabled or not self.page:
            return "Browser not available"
        
        try:
            self.page.screenshot(path=path)
            return f"Screenshot saved to {path}"
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return f"Error taking screenshot: {str(e)}"
    
    def close(self):
        """
        Close browser
        """
        self._stop_browser()
