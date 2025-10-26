import cv2
import mediapipe as mp
import numpy as np
import time
from typing import Optional, Tuple, List

class VideoProcessor:
    """Handles webcam capture, MediaPipe hand detection, and landmark visualization."""
    
    def __init__(self, camera_index: int = 1):
        self.camera_index = camera_index
        self.cap = None
        
        # Initialize MediaPipe Handsß
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.6,  # Slightly lower for better performance
            min_tracking_confidence=0.5
        )
        
        self.frame_width = 640
        self.frame_height = 480
    
    def start(self) -> bool:
        """Start video capture."""
        print(f"Attempting to open camera {self.camera_index}...")
        self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            print("Failed to open camera")
            return False
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        # Verify camera is working
        actual_width = self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        actual_height = self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        print(f"Camera opened: {int(actual_width)}x{int(actual_height)}")
        
        return True
    
    def read_frame(self) -> Tuple[Optional[np.ndarray], Optional[List]]:
        """
        Read a frame from the camera and process hand landmarks.
        
        Returns:
            Tuple of (annotated_frame, landmarks) or (None, None) if no frame
        """
        if not self.cap or not self.cap.isOpened():
            return None, None
        
        success, frame = self.cap.read()
        if not success:
            return None, None
        
        # Flip frame horizontally for mirror view
        frame = cv2.flip(frame, 1)
        
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False
        
        # Process with MediaPipe
        results = self.hands.process(rgb_frame)
        
        # Convert back to BGR for OpenCV
        rgb_frame.flags.writeable = True
        frame = cv2.cvtColor(rgb_frame, cv2.COLOR_RGB2BGR)
        
        landmarks = None
        
        # Draw hand landmarks if detected
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]  # Use first hand
            landmarks = hand_landmarks.landmark
            
            # Draw landmarks and connections
            self.mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                self.mp_hands.HAND_CONNECTIONS,
                self.mp_drawing_styles.get_default_hand_landmarks_style(),
                self.mp_drawing_styles.get_default_hand_connections_style()
            )
        
        return frame, landmarks
    
    def release(self):
        """Release video capture resources."""
        if self.cap:
            self.cap.release()
        self.hands.close()
    
    def get_frame_size(self) -> Tuple[int, int]:
        """Get frame dimensions (width, height)."""
        return self.frame_width, self.frame_height
