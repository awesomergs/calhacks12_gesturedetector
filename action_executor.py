import subprocess
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Dict

class ActionExecutor:
    """Executes macOS actions via AppleScript in non-blocking threads."""
    
    def __init__(self, max_workers: int = 3):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.action_map: Dict[str, Callable] = {
            "none": self._do_nothing,
            "volume_up": self._volume_up,
            "volume_down": self._volume_down,
            "pause_play": self._pause_play,
            "change_tab_right": self._change_tab_right,
            "change_tab_left": self._change_tab_left,
            "open_edge": self._open_edge,
            "open_spotify": self._open_spotify,
            "zoom_in": self._zoom_in,
            "zoom_out": self._zoom_out
        }
    
    def execute(self, action: str):
        """Execute an action in a background thread."""
        if action in self.action_map:
            self.executor.submit(self.action_map[action])
    
    def _run_applescript(self, script: str):
        """Run an AppleScript command."""
        try:
            subprocess.run(
                ["osascript", "-e", script],
                capture_output=True,
                timeout=2
            )
        except subprocess.TimeoutExpired:
            print(f"AppleScript timeout: {script[:50]}...")
        except Exception as e:
            print(f"AppleScript error: {e}")
    
    def _do_nothing(self):
        """No action."""
        pass
    
    def _volume_up(self):
        """Increase system volume by 6."""
        script = "set volume output volume (output volume of (get volume settings) + 6)"
        self._run_applescript(script)
    
    def _volume_down(self):
        """Decrease system volume by 6."""
        script = "set volume output volume (output volume of (get volume settings) - 6)"
        self._run_applescript(script)
    
    def _pause_play(self):
        """Toggle play/pause for Spotify or system media."""
        # Try Spotify first, fallback to system media key
        script = '''
        tell application "System Events"
            set spotifyRunning to (name of processes) contains "Spotify"
        end tell
        
        if spotifyRunning then
            tell application "Spotify" to playpause
        else
            tell application "System Events" to key code 16 using {command down}
        end if
        '''
        self._run_applescript(script)
    
    def _change_tab_right(self):
        """Navigate to next tab (Cmd+Option+Right)."""
        script = 'tell application "System Events" to key code 124 using {command down, option down}'
        self._run_applescript(script)
    
    def _change_tab_left(self):
        """Navigate to previous tab (Cmd+Option+Left)."""
        script = 'tell application "System Events" to key code 123 using {command down, option down}'
        self._run_applescript(script)
    
    def _open_edge(self):
        """Launch Microsoft Edge."""
        script = 'do shell script "open -a \'Microsoft Edge\'"'
        self._run_applescript(script)
    
    def _open_spotify(self):
        """Launch Spotify."""
        script = 'do shell script "open -a Spotify"'
        self._run_applescript(script)
    
    def _zoom_in(self):
        """Zoom in (Cmd+Plus)."""
        script = 'tell application "System Events" to keystroke "+" using {command down}'
        self._run_applescript(script)
    
    def _zoom_out(self):
        """Zoom out (Cmd+Minus)."""
        script = 'tell application "System Events" to keystroke "-" using {command down}'
        self._run_applescript(script)
    
    def shutdown(self):
        """Shutdown the executor."""
        self.executor.shutdown(wait=False)
