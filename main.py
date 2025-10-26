#!/usr/bin/env python3
"""
GestureLauncher - macOS Hand Gesture Control Application
"""

import sys
import time
from collections import deque
from typing import Optional, Dict

from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import QTimer

from config_manager import ConfigManager
from gesture_classifier import GestureClassifier
from action_executor import ActionExecutor
from video_processor import VideoProcessor
from ui.main_window import MainWindow


class GestureLauncher:
    """Main application controller with debouncing and cooldown."""
    
    def __init__(self):
        # Initialize components
        self.config_manager = ConfigManager()
        self.gesture_classifier = GestureClassifier()
        self.action_executor = ActionExecutor()
        self.video_processor = VideoProcessor()
        
        # Debouncing: require N consecutive frames
        self.debounce_frames = 5
        self.gesture_queue = deque(maxlen=self.debounce_frames)
        
        # Cooldown: prevent rapid re-triggering
        self.cooldown_duration = 0.75  # seconds
        self.gesture_cooldowns: Dict[str, float] = {}
        
        # UI
        self.window = None
        self.timer = None
        
        self.last_triggered_gesture = None
        self.processing = False  # Prevent overlapping frame processing
    
    def start(self):
        """Start the application."""
        # Start video capture
        print("Initializing camera...")
        if not self.video_processor.start():
            QMessageBox.critical(
                None,
                "Camera Error",
                "Failed to open camera. Please check your webcam connection and permissions."
            )
            return False
        print("Camera initialized successfully")
        
        # Create main window
        self.window = MainWindow(
            self.config_manager.DEFAULT_GESTURES,
            self.config_manager.AVAILABLE_ACTIONS,
            self.config_manager.config
        )
        
        # Connect signals
        gesture_panel = self.window.get_gesture_panel()
        gesture_panel.save_requested.connect(self.on_save_config)
        gesture_panel.reload_requested.connect(self.on_reload_config)
        
        self.window.show()
        
        # Start frame processing timer (30 FPS)
        self.timer = QTimer()
        self.timer.timeout.connect(self.process_frame)
        self.timer.start(33)  # ~30 FPS
        
        return True
    
    def process_frame(self):
        """Process a single frame: capture -> detect -> classify -> execute."""
        # Skip if already processing (prevents UI blocking)
        if self.processing:
            return
        
        self.processing = True
        
        try:
            # Read frame and detect landmarks
            frame, landmarks = self.video_processor.read_frame()
            
            if frame is not None:
                self.window.update_frame(frame)
            else:
                print("Warning: No frame captured from camera")
                self.processing = False
                return
            
            # Process gestures if landmarks detected
            if landmarks:
                gesture = self.gesture_classifier.predict(landmarks)
                
                # Add to debounce queue
                self.gesture_queue.append(gesture)
                
                # Check if gesture is confirmed (all frames in queue match)
                if len(self.gesture_queue) == self.debounce_frames:
                    confirmed_gesture = self._check_debounced_gesture()
                    
                    if confirmed_gesture:
                        self._handle_confirmed_gesture(confirmed_gesture)
            else:
                # No hand detected, clear queue
                self.gesture_queue.clear()
        except Exception as e:
            print(f"Error processing frame: {e}")
        finally:
            self.processing = False
    
    def _check_debounced_gesture(self) -> Optional[str]:
        """Check if all frames in queue show the same gesture."""
        if not self.gesture_queue:
            return None
        
        first_gesture = self.gesture_queue[0]
        if first_gesture is None:
            return None
        
        # All frames must match
        if all(g == first_gesture for g in self.gesture_queue):
            return first_gesture
        
        return None
    
    def _handle_confirmed_gesture(self, gesture: str):
        """Handle a confirmed gesture with cooldown check."""
        current_time = time.time()
        
        # Check cooldown
        if gesture in self.gesture_cooldowns:
            if current_time - self.gesture_cooldowns[gesture] < self.cooldown_duration:
                return  # Still in cooldown
        
        # Update cooldown
        self.gesture_cooldowns[gesture] = current_time
        
        # Get mapped action
        action = self.config_manager.get_action(gesture)
        
        # Update UI
        self.window.update_last_gesture(gesture.replace("_", " ").title())
        self.window.flash_gesture(gesture)
        
        # Execute action
        if action and action != "none":
            self.action_executor.execute(action)
            print(f"Gesture: {gesture} -> Action: {action}")
        
        # Clear queue to prevent repeat
        self.gesture_queue.clear()
    
    def on_save_config(self, config: Dict[str, str]):
        """Handle save configuration request."""
        if self.config_manager.save(config):
            QMessageBox.information(
                self.window,
                "Success",
                "Configuration saved successfully!"
            )
        else:
            QMessageBox.warning(
                self.window,
                "Error",
                "Failed to save configuration."
            )
    
    def on_reload_config(self):
        """Handle reload configuration request."""
        self.config_manager.load()
        gesture_panel = self.window.get_gesture_panel()
        gesture_panel.update_config(self.config_manager.config)
        
        QMessageBox.information(
            self.window,
            "Success",
            "Configuration reloaded!"
        )
    
    def shutdown(self):
        """Clean up resources."""
        if self.timer:
            self.timer.stop()
        
        self.video_processor.release()
        self.action_executor.shutdown()


def main():
    """Main entry point."""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle("Fusion")
    
    # Dark palette
    from PyQt6.QtGui import QPalette, QColor
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(26, 26, 26))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(200, 200, 200))
    palette.setColor(QPalette.ColorRole.Base, QColor(42, 42, 42))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(66, 66, 66))
    palette.setColor(QPalette.ColorRole.Text, QColor(200, 200, 200))
    palette.setColor(QPalette.ColorRole.Button, QColor(42, 42, 42))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(200, 200, 200))
    app.setPalette(palette)
    
    # Create and start application
    launcher = GestureLauncher()
    
    if not launcher.start():
        return 1
    
    # Run event loop
    result = app.exec()
    
    # Cleanup
    launcher.shutdown()
    
    return result


if __name__ == "__main__":
    sys.exit(main())
