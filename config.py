"""
Configuration file for the intimate activity detection system.
Modify these values to customize the behavior.
"""

# Detection thresholds
INTIMATE_THRESHOLD = 3  # Number of consecutive intimate detections to turn on
NON_INTIMATE_THRESHOLD = 5  # Number of consecutive non-intimate detections to turn off

# API configuration
API_HOST = "192.168.0.28"  # IP address or hostname for the light API
API_ENDPOINT_ON = "/wave/on/"
API_ENDPOINT_OFF = "/wave/off/"

# Detection settings
SCREENSHOT_INTERVAL = 1  # Seconds between screenshots
DETECTION_THRESHOLD = 0.25  # CLIP model confidence threshold (0.0-1.0)
