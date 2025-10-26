from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QStatusBar, QSplitter
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCloseEvent
from typing import Dict
import time

from ui.video_widget import VideoWidget
from ui.gesture_panel import GesturePanel


class MainWindow(QMainWindow):
    """Main application window with split view."""
    
    def __init__(self, gestures: list, actions: list, config: Dict[str, str]):
        super().__init__()
        self.gestures = gestures
        self.actions = actions
        self.config = config
        
        # FPS tracking
        self.frame_times = []
        self.last_gesture = "None"
        
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("GestureLauncher - Hand Gesture Control")
        self.setMinimumSize(1200, 700)
        
        # Central widget with splitter
        central = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel: Video widget
        self.video_widget = VideoWidget()
        splitter.addWidget(self.video_widget)
        
        # Right panel: Gesture mappings
        self.gesture_panel = GesturePanel(self.gestures, self.actions, self.config)
        splitter.addWidget(self.gesture_panel)
        
        # Set split ratio (60/40)
        splitter.setStretchFactor(0, 60)
        splitter.setStretchFactor(1, 40)
        
        layout.addWidget(splitter)
        central.setLayout(layout)
        self.setCentralWidget(central)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status_bar()
        
        # Style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1a1a;
            }
            QStatusBar {
                background-color: #2a2a2a;
                color: #aaa;
                border-top: 1px solid #333;
            }
        """)
    
    def update_frame(self, frame):
        """Update video frame."""
        self.video_widget.update_frame(frame)
        
        # Update FPS
        current_time = time.time()
        self.frame_times.append(current_time)
        
        # Keep only last second of frame times
        self.frame_times = [t for t in self.frame_times if current_time - t < 1.0]
        
        self.update_status_bar()
    
    def update_last_gesture(self, gesture: str):
        """Update last detected gesture."""
        self.last_gesture = gesture if gesture else "None"
        self.update_status_bar()
    
    def update_status_bar(self):
        """Update status bar with FPS and last gesture."""
        fps = len(self.frame_times) if self.frame_times else 0
        self.status_bar.showMessage(f"FPS: {fps} | Last Gesture: {self.last_gesture}")
    
    def flash_gesture(self, gesture: str):
        """Flash highlight for a gesture."""
        self.gesture_panel.flash_gesture(gesture)
    
    def get_video_widget(self):
        """Get video widget reference."""
        return self.video_widget
    
    def get_gesture_panel(self):
        """Get gesture panel reference."""
        return self.gesture_panel
    
    def closeEvent(self, event: QCloseEvent):
        """Handle window close event."""
        event.accept()
