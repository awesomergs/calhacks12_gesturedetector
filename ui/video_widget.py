from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPixmap
import cv2
import numpy as np

class VideoWidget(QLabel):
    """Widget to display OpenCV video frames."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("QLabel { background-color: #1a1a1a; border: 1px solid #333; color: #888; }")
        self.setMinimumSize(400, 300)
        self.setScaledContents(False)
        self.setText("Initializing camera...")
    
    def update_frame(self, frame: np.ndarray):
        """Update the displayed frame."""
        if frame is None:
            return
        
        try:
            # Clear loading text on first frame
            if self.text():
                self.setText("")
            
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_frame.shape
            bytes_per_line = ch * w
            
            # Create QImage with copied data to ensure it persists
            # Use copy to ensure data is not garbage collected
            rgb_frame_copy = rgb_frame.copy()
            qt_image = QImage(rgb_frame_copy.data, w, h, bytes_per_line, QImage.Format.Format_RGB888).copy()
            
            # Scale to fit widget while maintaining aspect ratio
            pixmap = QPixmap.fromImage(qt_image)
            scaled_pixmap = pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            
            self.setPixmap(scaled_pixmap)
        except Exception as e:
            print(f"Error updating frame: {e}")
