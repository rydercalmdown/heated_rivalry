"""
Screenshot capture utilities for macOS.
Captures the primary MacBook display using the mss library.
Excludes the toast notification area from screenshots.
"""

import mss
from PIL import Image
import logging

logger = logging.getLogger(__name__)

# Toast region to exclude (will be set by toast module)
TOAST_REGION = None


def set_toast_region(region):
    """
    Set the toast region to exclude from screenshots.
    
    Args:
        region: Tuple of (x, y, width, height) or None
    """
    global TOAST_REGION
    TOAST_REGION = region


def capture_primary_display() -> Image.Image:
    """
    Capture a screenshot of the primary MacBook display.
    
    Returns:
        PIL.Image: The captured screenshot as a PIL Image object.
        
    Raises:
        Exception: If screenshot capture fails (e.g., missing permissions).
    """
    try:
        logger.debug("Initializing mss screenshot capture...")
        with mss.mss() as sct:
            # Get the primary monitor (usually monitor 1, as monitor 0 is all monitors combined)
            # On macOS, the primary display is typically monitor 1
            logger.debug(f"Available monitors: {len(sct.monitors)}")
            primary_monitor = sct.monitors[1]
            logger.debug(f"Using primary monitor: {primary_monitor}")
            
            # Capture the screen
            logger.debug("Capturing screen...")
            screenshot = sct.grab(primary_monitor)
            logger.debug(f"Screenshot captured: {screenshot.size}")
            
            # Convert to PIL Image
            logger.debug("Converting to PIL Image...")
            img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
            logger.debug(f"Image converted: {img.size} pixels, mode: {img.mode}")
            
            # Crop out toast region if it exists
            global TOAST_REGION
            if TOAST_REGION is not None:
                toast_x, toast_y, toast_width, toast_height = TOAST_REGION
                # Crop the toast area by replacing it with black or cropping the image
                # We'll crop a slightly larger area to ensure we don't capture the toast
                crop_margin = 10
                crop_x = max(0, toast_x - crop_margin)
                crop_y = max(0, toast_y - crop_margin)
                crop_width = min(img.width - crop_x, toast_width + crop_margin * 2)
                crop_height = min(img.height - crop_y, toast_height + crop_margin * 2)
                
                # Create a mask to black out the toast region
                from PIL import ImageDraw
                draw = ImageDraw.Draw(img)
                draw.rectangle(
                    [(crop_x, crop_y), (crop_x + crop_width, crop_y + crop_height)],
                    fill="black"
                )
                logger.debug(f"Cropped toast region: ({crop_x}, {crop_y}, {crop_width}, {crop_height})")
            
            return img
            
    except Exception as e:
        logger.error(f"Failed to capture screenshot: {e}")
        logger.error("Make sure you have granted screen recording permissions in System Preferences > Security & Privacy")
        raise
