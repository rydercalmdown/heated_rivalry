"""
Light control API client.
Sends commands to control a light via HTTP API.
"""

import requests
import logging
from config import API_HOST, API_ENDPOINT_ON, API_ENDPOINT_OFF

logger = logging.getLogger(__name__)

# API configuration
API_BASE_URL = f"http://{API_HOST}"


def turn_light_on() -> bool:
    """
    Send a command to turn the light on.
    
    Returns:
        bool: True if the request was successful, False otherwise
    """
    try:
        url = f"{API_BASE_URL}{API_ENDPOINT_ON}"
        logger.info(f"Sending light ON command to {url}")
        response = requests.post(url, timeout=5)
        response.raise_for_status()
        logger.info("Light turned on successfully")
        return True
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to turn light on: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error turning light on: {e}")
        return False


def turn_light_off() -> bool:
    """
    Send a command to turn the light off.
    
    Returns:
        bool: True if the request was successful, False otherwise
    """
    try:
        url = f"{API_BASE_URL}{API_ENDPOINT_OFF}"
        logger.info(f"Sending light OFF command to {url}")
        response = requests.post(url, timeout=5)
        response.raise_for_status()
        logger.info("Light turned off successfully")
        return True
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to turn light off: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error turning light off: {e}")
        return False
