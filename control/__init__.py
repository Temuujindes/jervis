"""
Control Module
Desktop, browser, and file operations
"""

from .desktop import open_app, close_app, type_text, press_key, take_screenshot, test
from .browser import search_google, open_url, search_youtube, get_page_text, search_and_summarize, test
from .files import create_file, read_file, write_file, list_folder, create_folder, delete_file, test

__all__ = ['open_app', 'close_app', 'type_text', 'press_key', 'take_screenshot', 'test', 'search_google', 'open_url', 'search_youtube', 'get_page_text', 'search_and_summarize', 'create_file', 'read_file', 'write_file', 'list_folder', 'create_folder', 'delete_file']
