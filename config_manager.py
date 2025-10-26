import json
from pathlib import Path
from typing import Dict

class ConfigManager:
    """Manages configuration persistence for gesture-to-action mappings."""
    
    DEFAULT_GESTURES = [
        "index_finger",
        "victory_sign",
        "three_fingers",
        "palm",
        "thumbs_up",
        "thumbs_down",
        "rock_on",
        "call_me",
        "L",
        "middle_finger",
        "point_right",
        "point_left",
        "okay",
        "gun_hands"
    ]
    
    AVAILABLE_ACTIONS = [
        "none",
        "volume_up",
        "volume_down",
        "pause_play",
        "change_tab_right",
        "change_tab_left",
        "open_edge",
        "open_spotify",
        "zoom_in",
        "zoom_out"
    ]
    
    def __init__(self):
        self.config_dir = Path.home() / "Library" / "Application Support" / "GestureLauncher"
        self.config_file = self.config_dir / "config.json"
        self.config: Dict[str, str] = {}
        self._ensure_config_exists()
        self.load()
    
    def _ensure_config_exists(self):
        """Create config directory and default config file if they don't exist."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        if not self.config_file.exists():
            default_config = {gesture: "none" for gesture in self.DEFAULT_GESTURES}
            with open(self.config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
    
    def load(self) -> Dict[str, str]:
        """Load configuration from JSON file."""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
            
            # Ensure all default gestures exist
            for gesture in self.DEFAULT_GESTURES:
                if gesture not in self.config:
                    self.config[gesture] = "none"
            
            return self.config
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading config: {e}")
            self.config = {gesture: "none" for gesture in self.DEFAULT_GESTURES}
            return self.config
    
    def save(self, config: Dict[str, str]):
        """Save configuration to JSON file."""
        try:
            self.config = config
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except IOError as e:
            print(f"Error saving config: {e}")
            return False
    
    def get_action(self, gesture: str) -> str:
        """Get the action mapped to a gesture."""
        return self.config.get(gesture, "none")
    
    def set_action(self, gesture: str, action: str):
        """Set the action for a gesture."""
        if gesture in self.DEFAULT_GESTURES and action in self.AVAILABLE_ACTIONS:
            self.config[gesture] = action
