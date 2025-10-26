# GestureLauncher - Usage Guide

## Quick Start

### Installation

1. **Create and activate virtual environment:**
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python main.py
   # OR
   ./run.sh
   ```

## Gesture Recognition Guide

### Supported Gestures

1. **Index Finger** 🫵
   - Only index finger extended, all others folded
   - Point upward or forward

2. **Victory Sign** ✌️
   - Index and middle fingers extended in V shape
   - Ring, pinky, and thumb folded

3. **Three Fingers** 🤟
   - Index, middle, and ring fingers extended
   - Pinky and thumb folded

4. **Palm** 🖐
   - All five fingers extended
   - Open hand facing camera

5. **Thumbs Up** 👍
   - Thumb pointing upward
   - All other fingers folded into fist

6. **Thumbs Down** 👎
   - Thumb pointing downward
   - All other fingers folded

7. **Rock On** 🤘
   - Index and pinky extended
   - Middle and ring folded (devil horns)

8. **Call Me** 🤙
   - Thumb and pinky extended (shaka sign)
   - Index, middle, ring folded

9. **L Shape** 
   - Index finger up, thumb extended horizontally
   - Forms an "L" shape

10. **Middle Finger** 🖕
    - Only middle finger extended
    - All others folded

11. **Point Right** 👉
    - Index finger extended
    - Hand rotated to point right

12. **Point Left** 👈
    - Index finger extended
    - Hand rotated to point left

13. **Okay Sign** 👌
    - Index and thumb tips touching (circle)
    - Other three fingers extended

14. **Gun Hands** 🔫
    - Index and middle together, thumb up
    - Ring and pinky folded

## Available Actions

### Volume Control
- **volume_up**: Increase system volume by 6
- **volume_down**: Decrease system volume by 6

### Media Control
- **pause_play**: Play/pause Spotify or system media

### Navigation
- **change_tab_right**: Next tab (Cmd+Option+Right)
- **change_tab_left**: Previous tab (Cmd+Option+Left)
- **zoom_in**: Zoom in (Cmd+Plus)
- **zoom_out**: Zoom out (Cmd+Minus)

### App Launching
- **open_edge**: Launch Microsoft Edge
- **open_spotify**: Launch Spotify

### Default
- **none**: No action (default for all gestures)

## Configuration

### Mapping Gestures to Actions

1. Launch the application
2. In the right panel, use dropdown menus to map gestures to actions
3. Click **Save Actions** to persist your configuration
4. Configuration is saved to: `~/Library/Application Support/GestureLauncher/config.json`

### Example Configuration

```json
{
  "index_finger": "none",
  "victory_sign": "pause_play",
  "three_fingers": "change_tab_right",
  "palm": "none",
  "thumbs_up": "volume_up",
  "thumbs_down": "volume_down",
  "rock_on": "open_spotify",
  "call_me": "open_edge",
  "L": "none",
  "middle_finger": "none",
  "point_right": "change_tab_right",
  "point_left": "change_tab_left",
  "okay": "none",
  "gun_hands": "zoom_in"
}
```

## Tips for Best Recognition

1. **Lighting**: Ensure good lighting on your hand
2. **Distance**: Keep hand 1-2 feet from camera
3. **Background**: Plain background works best
4. **Stability**: Hold gesture steady for ~0.5 seconds
5. **Single Hand**: Use only one hand at a time
6. **Clear Gestures**: Make distinct, clear hand shapes

## UI Features

### Left Panel (Video Feed)
- Real-time webcam feed
- Blue landmark overlay on detected hand
- Green connection lines between landmarks

### Right Panel (Controls)
- Scrollable list of all 14 gestures
- Dropdown to select action for each gesture
- **Save Actions**: Persist configuration
- **Reload**: Load saved configuration

### Status Bar
- **FPS**: Current frame rate
- **Last Gesture**: Most recently detected gesture

### Visual Feedback
- When a gesture triggers an action, its row flashes green

## Troubleshooting

### Camera Issues
- **Problem**: "Failed to open camera"
- **Solution**: Check camera permissions in System Preferences > Privacy & Security > Camera

### Gesture Not Detected
- **Problem**: Hand visible but gesture not recognized
- **Solution**: 
  - Adjust hand position and lighting
  - Make gesture more distinct
  - Check that landmarks are visible (blue dots)

### Action Not Executing
- **Problem**: Gesture detected but action doesn't work
- **Solution**:
  - Verify the app is installed (for open_edge, open_spotify)
  - Check Accessibility permissions for AppleScript
  - Ensure action is not set to "none"

### Performance Issues
- **Problem**: Low FPS or lag
- **Solution**:
  - Close other camera applications
  - Reduce window size
  - Check system resources

## Advanced

### Debouncing
- Gestures require 5 consecutive frames to confirm
- Prevents false positives from hand movement

### Cooldown
- 0.75 second cooldown per gesture
- Prevents rapid re-triggering

### Customization
- Edit `gesture_classifier.py` to adjust detection thresholds
- Modify `action_executor.py` to add new actions
- Update `config_manager.py` to add new gestures

## Keyboard Shortcuts

Currently none - all control via gestures!

## Permissions Required

### macOS Permissions
1. **Camera**: Required for video capture
2. **Accessibility**: Required for keyboard/system control (AppleScript)

Grant these in: **System Preferences > Privacy & Security**
