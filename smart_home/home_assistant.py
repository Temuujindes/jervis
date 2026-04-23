"""
Home Assistant Module
Home Assistant REST API integration
"""

import logging
import requests
from typing import Optional

logger = logging.getLogger(__name__)

from config import SMART_HOME_ENABLED, HA_URL, HA_TOKEN


def _get_headers():
    """
    Get headers for Home Assistant API
    
    Returns:
        dict: Headers with authorization
    """
    return {
        "Authorization": f"Bearer {HA_TOKEN}",
        "Content-Type": "application/json"
    }


def turn_on(entity_id: str) -> str:
    """
    Turn on Home Assistant entity
    
    Args:
        entity_id (str): Entity ID (e.g., "light.living_room")
        
    Returns:
        str: Status message
    """
    if not SMART_HOME_ENABLED:
        return "Smart home disabled in config"
    
    try:
        url = f"{HA_URL}/api/services/homeassistant/turn_on"
        response = requests.post(url, json={"entity_id": entity_id}, headers=_get_headers(), timeout=5)
        
        if response.status_code == 200:
            return f"Turned on {entity_id}"
        else:
            return f"Failed to turn on {entity_id}: {response.status_code}"
    except Exception as e:
        logger.error(f"Error turning on entity: {e}")
        return f"Error: {str(e)}"


def turn_off(entity_id: str) -> str:
    """
    Turn off Home Assistant entity
    
    Args:
        entity_id (str): Entity ID
        
    Returns:
        str: Status message
    """
    if not SMART_HOME_ENABLED:
        return "Smart home disabled in config"
    
    try:
        url = f"{HA_URL}/api/services/homeassistant/turn_off"
        response = requests.post(url, json={"entity_id": entity_id}, headers=_get_headers(), timeout=5)
        
        if response.status_code == 200:
            return f"Turned off {entity_id}"
        else:
            return f"Failed to turn off {entity_id}: {response.status_code}"
    except Exception as e:
        logger.error(f"Error turning off entity: {e}")
        return f"Error: {str(e)}"


def toggle(entity_id: str) -> str:
    """
    Toggle Home Assistant entity
    
    Args:
        entity_id (str): Entity ID
        
    Returns:
        str: Status message
    """
    if not SMART_HOME_ENABLED:
        return "Smart home disabled in config"
    
    try:
        url = f"{HA_URL}/api/services/homeassistant/toggle"
        response = requests.post(url, json={"entity_id": entity_id}, headers=_get_headers(), timeout=5)
        
        if response.status_code == 200:
            return f"Toggled {entity_id}"
        else:
            return f"Failed to toggle {entity_id}: {response.status_code}"
    except Exception as e:
        logger.error(f"Error toggling entity: {e}")
        return f"Error: {str(e)}"


def get_state(entity_id: str) -> str:
    """
    Get state of Home Assistant entity
    
    Args:
        entity_id (str): Entity ID
        
    Returns:
        str: Entity state
    """
    if not SMART_HOME_ENABLED:
        return "Smart home disabled in config"
    
    try:
        url = f"{HA_URL}/api/states/{entity_id}"
        response = requests.get(url, headers=_get_headers(), timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            return data.get("state", "unknown")
        else:
            return f"Failed to get state: {response.status_code}"
    except Exception as e:
        logger.error(f"Error getting state: {e}")
        return f"Error: {str(e)}"


def test() -> None:
    """
    Test Home Assistant connection
    """
    print("Testing Home Assistant connection...")
    
    if not SMART_HOME_ENABLED:
        print("Smart home disabled in config, skipping test")
        return
    
    if not HA_TOKEN:
        print("No HA_TOKEN configured, skipping test")
        return
    
    try:
        # Try to get states
        url = f"{HA_URL}/api/states"
        response = requests.get(url, headers=_get_headers(), timeout=5)
        
        if response.status_code == 200:
            print(f"Connected to Home Assistant at {HA_URL}")
            states = response.json()
            print(f"Found {len(states)} entities")
        else:
            print(f"Failed to connect: {response.status_code}")
    except Exception as e:
        print(f"Error: {e}")
    
    print("Home Assistant test complete.")


if __name__ == "__main__":
    test()
