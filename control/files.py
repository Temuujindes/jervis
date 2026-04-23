"""
File System Control Module
File operations in workspace directory
"""

import os
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

from config import WORKSPACE_DIR


def _get_path(name: str) -> Path:
    """
    Get full path for file/folder in workspace
    
    Args:
        name (str): File/folder name
        
    Returns:
        Path: Full path
    """
    return Path(WORKSPACE_DIR) / name


def create_file(name: str, content: str = "") -> str:
    """
    Create file with content
    
    Args:
        name (str): File name
        content (str): File content
        
    Returns:
        str: Status message
    """
    try:
        path = _get_path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return f"Created file: {name}"
    except Exception as e:
        logger.error(f"Error creating file: {e}")
        return f"Failed to create file: {str(e)}"


def read_file(name: str) -> str:
    """
    Read file content
    
    Args:
        name (str): File name
        
    Returns:
        str: File content
    """
    try:
        path = _get_path(name)
        if not path.exists():
            return f"File not found: {name}"
        content = path.read_text(encoding='utf-8')
        return content
    except Exception as e:
        logger.error(f"Error reading file: {e}")
        return f"Failed to read file: {str(e)}"


def write_file(name: str, content: str) -> str:
    """
    Write content to file (overwrite)
    
    Args:
        name (str): File name
        content (str): Content to write
        
    Returns:
        str: Status message
    """
    try:
        path = _get_path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return f"Wrote to file: {name}"
    except Exception as e:
        logger.error(f"Error writing file: {e}")
        return f"Failed to write file: {str(e)}"


def append_file(name: str, content: str) -> str:
    """
    Append content to file
    
    Args:
        name (str): File name
        content (str): Content to append
        
    Returns:
        str: Status message
    """
    try:
        path = _get_path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'a', encoding='utf-8') as f:
            f.write(content)
        return f"Appended to file: {name}"
    except Exception as e:
        logger.error(f"Error appending to file: {e}")
        return f"Failed to append to file: {str(e)}"


def list_folder(path: str = ".") -> str:
    """
    List files in folder
    
    Args:
        path (str): Folder path (relative to workspace)
        
    Returns:
        str: List of files
    """
    try:
        folder_path = _get_path(path) if path != "." else Path(WORKSPACE_DIR)
        if not folder_path.exists():
            return f"Folder not found: {path}"
        
        items = []
        for item in folder_path.iterdir():
            items.append(f"{'[DIR] ' if item.is_dir() else '[FILE] '}{item.name}")
        
        return "\n".join(items) if items else "Folder is empty"
    except Exception as e:
        logger.error(f"Error listing folder: {e}")
        return f"Failed to list folder: {str(e)}"


def create_folder(name: str) -> str:
    """
    Create folder
    
    Args:
        name (str): Folder name
        
    Returns:
        str: Status message
    """
    try:
        path = _get_path(name)
        path.mkdir(parents=True, exist_ok=True)
        return f"Created folder: {name}"
    except Exception as e:
        logger.error(f"Error creating folder: {e}")
        return f"Failed to create folder: {str(e)}"


def delete_file(name: str) -> str:
    """
    Delete file or folder
    
    Args:
        name (str): File/folder name
        
    Returns:
        str: Status message
    """
    try:
        path = _get_path(name)
        if not path.exists():
            return f"File not found: {name}"
        
        if path.is_dir():
            import shutil
            shutil.rmtree(path)
        else:
            path.unlink()
        
        return f"Deleted: {name}"
    except Exception as e:
        logger.error(f"Error deleting file: {e}")
        return f"Failed to delete: {str(e)}"


def test() -> None:
    """
    Test file operations
    """
    print("Testing file operations...")
    
    # Create file
    print(create_file("test.txt", "Hello Jarvis"))
    
    # Read file
    content = read_file("test.txt")
    print(f"Read: {content}")
    
    # Append
    print(append_file("test.txt", "\nAppended text"))
    
    # List folder
    print(list_folder())
    
    # Delete
    print(delete_file("test.txt"))
    
    print("File operations test complete.")


if __name__ == "__main__":
    test()
