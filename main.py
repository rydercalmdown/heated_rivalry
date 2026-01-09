"""
Main script for intimate activity detection and light control.
Captures screenshots every 5 seconds, detects intimate activity, and controls a light.
"""

import time
import logging
import sys
import threading

# Configure logging IMMEDIATELY before any other imports
# Set to WARNING to reduce verbosity - only show errors
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ],
    force=True  # Force reconfiguration if already configured
)

logger = logging.getLogger(__name__)

# Now import other modules
from screenshot import capture_primary_display
from detector import detect_intimate_activity
from light_controller import turn_light_on, turn_light_off
from toast import get_toast, show_toast, hide_toast, destroy_toast, update_toast
from config import (
    SCREENSHOT_INTERVAL,
    INTIMATE_THRESHOLD,
    NON_INTIMATE_THRESHOLD,
    DETECTION_THRESHOLD
)




def main():
    """Main detection loop."""
    print("Initializing...")
    
    # Initialize toast (on main thread)
    toast = get_toast()
    toast.initialize()
    
    # Initialize light to OFF state
    turn_light_off()
    
    # State management
    light_on = False
    toast_visible = False
    intimate_count = 0
    non_intimate_count = 0
    iteration_count = 0
    
    print("Loading AI model...")
    try:
        # Initialize detector (will load model on first call)
        from PIL import Image
        test_img = Image.new('RGB', (100, 100), color='red')
        _, _ = detect_intimate_activity(test_img, threshold=DETECTION_THRESHOLD)
    except Exception as e:
        print(f"Error: Failed to initialize model: {e}")
        return
    
    print("Ready. Press Ctrl+C to stop.\n")
    
    try:
        while True:
            try:
                # Capture screenshot
                screenshot = capture_primary_display()
                
                # Detect intimate activity
                is_intimate, best_prompt = detect_intimate_activity(screenshot, threshold=DETECTION_THRESHOLD)
                
                if is_intimate:
                    print(f"Detecting... NAUGHTY 🍆 ({best_prompt})")
                    # Reset non-intimate counter
                    non_intimate_count = 0
                    # Increment intimate counter
                    intimate_count += 1
                    
                    # Turn on light and show toast if threshold reached
                    if not light_on and intimate_count >= INTIMATE_THRESHOLD:
                        if turn_light_on():
                            light_on = True
                            intimate_count = 0  # Reset counter after turning on
                        
                        # Show toast notification
                        if not toast_visible:
                            show_toast()
                            toast_visible = True
                else:
                    print("Detecting... Safe ✅")
                    # Reset intimate counter
                    intimate_count = 0
                    # Increment non-intimate counter
                    non_intimate_count += 1
                    
                    # Hide toast and turn off light if threshold reached
                    if non_intimate_count >= NON_INTIMATE_THRESHOLD:
                        # Hide toast notification if visible
                        if toast_visible:
                            hide_toast()
                            toast_visible = False
                        
                        # Turn off light if it's on
                        if light_on:
                            if turn_light_off():
                                light_on = False
                        
                        # Reset counter after threshold reached
                        non_intimate_count = 0
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error(f"Error: {e}")
                # Continue running despite errors
            
            # Update toast window (process tkinter events)
            update_toast()
            
            # Wait before next iteration
            time.sleep(SCREENSHOT_INTERVAL)
    
    except KeyboardInterrupt:
        pass
    finally:
        # Ensure light is turned off on exit
        if light_on:
            turn_light_off()
        
        # Hide and destroy toast
        if toast_visible:
            hide_toast()
        
        destroy_toast()
        print("\nShutting down...")


if __name__ == "__main__":
    main()
