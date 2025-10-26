# GestureLauncher - macOS Hand Gesture Control

Control your Mac with hand gestures using your webcam!

## Features
- 14 recognizable hand gestures
- Real-time gesture detection with MediaPipe
- Visual feedback with landmark overlay
- Configurable action mappings
- System control: volume, media playback, tab navigation, zoom, app launching

## Installation

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Supported Gestures
- Index finger, Victory sign, Three fingers, Palm
- Thumbs up/down, Rock on, Call me
- L shape, Middle finger
- Point left/right, Okay sign, Gun hands

## Actions
- Volume control, Media playback
- Tab navigation, Zoom in/out
- Launch apps (Edge, Spotify)

## Configuration
Settings are saved to: `~/Library/Application Support/GestureLauncher/config.json`
