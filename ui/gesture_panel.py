from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                              QComboBox, QPushButton, QScrollArea)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from typing import Dict

class GestureRow(QWidget):
    """Single row for gesture -> action mapping."""
    
    action_changed = pyqtSignal(str, str)  # gesture, action
    
    def __init__(self, gesture: str, actions: list, current_action: str, parent=None):
        super().__init__(parent)
        self.gesture = gesture
        self.setup_ui(gesture, actions, current_action)
    
    def setup_ui(self, gesture: str, actions: list, current_action: str):
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        
        # Gesture label
        gesture_label = QLabel(gesture.replace("_", " ").title())
        gesture_label.setMinimumWidth(150)
        gesture_label.setStyleSheet("QLabel { font-weight: bold; }")
        
        # Action dropdown
        self.action_combo = QComboBox()
        self.action_combo.addItems(actions)
        self.action_combo.setCurrentText(current_action)
        self.action_combo.currentTextChanged.connect(
            lambda action: self.action_changed.emit(self.gesture, action)
        )
        
        layout.addWidget(gesture_label)
        layout.addWidget(self.action_combo, 1)
        
        self.setLayout(layout)
        self.setStyleSheet("QWidget { background-color: #2a2a2a; border-radius: 4px; }")
    
    def flash_highlight(self):
        """Flash green to indicate gesture triggered."""
        self.setStyleSheet("QWidget { background-color: #2d5a2d; border: 2px solid #4a9; border-radius: 4px; }")
        QTimer.singleShot(300, self.reset_style)
    
    def reset_style(self):
        """Reset to normal style."""
        self.setStyleSheet("QWidget { background-color: #2a2a2a; border-radius: 4px; }")
    
    def get_action(self) -> str:
        """Get selected action."""
        return self.action_combo.currentText()


class GesturePanel(QWidget):
    """Right panel with gesture-to-action mappings and control buttons."""
    
    save_requested = pyqtSignal(dict)  # config dict
    reload_requested = pyqtSignal()
    
    def __init__(self, gestures: list, actions: list, config: Dict[str, str], parent=None):
        super().__init__(parent)
        self.gestures = gestures
        self.actions = actions
        self.gesture_rows: Dict[str, GestureRow] = {}
        self.setup_ui(config)
    
    def setup_ui(self, config: Dict[str, str]):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # Title
        title = QLabel("Gesture Mappings")
        title.setStyleSheet("QLabel { font-size: 16px; font-weight: bold; margin-bottom: 10px; }")
        main_layout.addWidget(title)
        
        # Scroll area for gesture rows
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { 
                border: 1px solid #333; 
                background-color: #1a1a1a; 
            }
            QScrollBar:vertical {
                background: #2a2a2a;
                width: 12px;
            }
            QScrollBar::handle:vertical {
                background: #4a4a4a;
                border-radius: 6px;
            }
        """)
        
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout()
        scroll_layout.setSpacing(8)
        
        # Create gesture rows
        for gesture in self.gestures:
            current_action = config.get(gesture, "none")
            row = GestureRow(gesture, self.actions, current_action)
            row.action_changed.connect(self.on_action_changed)
            self.gesture_rows[gesture] = row
            scroll_layout.addWidget(row)
        
        scroll_layout.addStretch()
        scroll_widget.setLayout(scroll_layout)
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)
        
        # Control buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save Actions")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2a5a8a;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a6a9a;
            }
        """)
        save_btn.clicked.connect(self.on_save_clicked)
        
        reload_btn = QPushButton("Reload")
        reload_btn.setStyleSheet("""
            QPushButton {
                background-color: #5a5a5a;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #6a6a6a;
            }
        """)
        reload_btn.clicked.connect(self.reload_requested.emit)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(reload_btn)
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
    
    def on_action_changed(self, gesture: str, action: str):
        """Handle action change for a gesture."""
        pass  # Just update internal state
    
    def on_save_clicked(self):
        """Emit save signal with current configuration."""
        config = {gesture: row.get_action() for gesture, row in self.gesture_rows.items()}
        self.save_requested.emit(config)
    
    def flash_gesture(self, gesture: str):
        """Flash highlight for a gesture."""
        if gesture in self.gesture_rows:
            self.gesture_rows[gesture].flash_highlight()
    
    def update_config(self, config: Dict[str, str]):
        """Update all dropdowns from config."""
        for gesture, action in config.items():
            if gesture in self.gesture_rows:
                combo = self.gesture_rows[gesture].action_combo
                # Block signals to prevent lag during batch updates
                combo.blockSignals(True)
                combo.setCurrentText(action)
                combo.blockSignals(False)
