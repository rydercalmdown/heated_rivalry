# Heated Rivalry Hockey Stick
A Python script that monitors screen content for intimate activity using AI and controls a smart light accordingly.

## Features

- Captures screenshots from the primary MacBook display every second
- Uses CLIP AI model to detect intimate/romantic scenes (kissing, close physical contact, etc.)
- Displays a red toast notification when intimate activity is detected
- Controls a smart light via HTTP API
- Requires 3 consecutive intimate detections to activate
- Requires 5 consecutive non-intimate detections to deactivate

## Requirements

- macOS (for screen capture)
- Python 3.10+
- `uv` package manager (for virtual environment management)
- Screen recording permissions (granted in System Preferences)

## Installation

1. Install dependencies:
   ```bash
   make install
   ```

2. Grant screen recording permissions:
   - Go to System Preferences > Security & Privacy > Privacy > Screen Recording
   - Add Terminal (or your IDE) to the allowed apps list

## Usage

Run the script:
```bash
make run
```

The script will:
- Initialize the AI model (first run may take a minute to download)
- Start capturing screenshots every second
- Show a toast notification and control the light based on detections

Press `Ctrl+C` to stop.

## Configuration

Edit `main.py` to adjust:

- `SCREENSHOT_INTERVAL`: Time between screenshots (default: 1 second)
- `INTIMATE_THRESHOLD`: Consecutive intimate detections to activate (default: 3)
- `NON_INTIMATE_THRESHOLD`: Consecutive non-intimate detections to deactivate (default: 5)
- `DETECTION_THRESHOLD`: AI confidence threshold (default: 0.25)

Edit `light_controller.py` to change the API endpoint:
- `API_BASE_URL`: Base URL for the light API (default: `http://192.168.0.28`)
- Endpoints: `/wave/on/` and `/wave/off/`

## Makefile Commands

- `make install` - Install Python dependencies
- `make run` - Run the detection script
- `make clean` - Remove virtual environment and cache files
- `make help` - Show available commands

## How It Works

1. Captures screenshot from primary display
2. Processes image with CLIP model to detect intimate scenes
3. Uses counter-based logic:
   - 3 consecutive intimate detections → turn on light and show toast
   - 5 consecutive non-intimate detections → turn off light and hide toast
4. Sends HTTP POST requests to control the light
5. Excludes toast notification area from screenshots to avoid false positives

## Notes

- The AI model downloads automatically on first run (~600MB)
- The toast notification appears in the top right corner
- Screenshots exclude the toast area to prevent detection interference
- The script initializes the light to OFF state on startup
