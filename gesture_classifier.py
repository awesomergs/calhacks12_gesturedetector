import numpy as np
import math
from typing import Optional, List

class GestureClassifier:
    """Classifies hand gestures from MediaPipe landmarks using geometric heuristics."""
    
    # MediaPipe hand landmark indices
    WRIST = 0
    THUMB_CMC = 1
    THUMB_MCP = 2
    THUMB_IP = 3
    THUMB_TIP = 4
    INDEX_MCP = 5
    INDEX_PIP = 6
    INDEX_DIP = 7
    INDEX_TIP = 8
    MIDDLE_MCP = 9
    MIDDLE_PIP = 10
    MIDDLE_DIP = 11
    MIDDLE_TIP = 12
    RING_MCP = 13
    RING_PIP = 14
    RING_DIP = 15
    RING_TIP = 16
    PINKY_MCP = 17
    PINKY_PIP = 18
    PINKY_DIP = 19
    PINKY_TIP = 20
    
    def __init__(self):
        self.confidence_threshold = 0.65  # Lower threshold OK with 5-frame debouncing
    
    def predict(self, landmarks: List) -> Optional[str]:
        """
        Predict gesture from normalized landmarks.
        
        Args:
            landmarks: List of 21 landmarks, each with x, y, z coordinates
        
        Returns:
            Gesture name or None if no confident match
        """
        if not landmarks or len(landmarks) != 21:
            return None
        
        # Convert to numpy array for easier manipulation
        points = np.array([[lm.x, lm.y, lm.z] for lm in landmarks])
        
        # Detect handedness (left vs right)
        is_right_hand = self._detect_handedness(points)
        
        # Check all gestures and get confidence scores
        gestures = [
            ("okay", self._detect_okay(points)),
            ("thumbs_up", self._detect_thumbs_up(points)),
            ("thumbs_down", self._detect_thumbs_down(points)),
            ("point_right", self._detect_point_right(points, is_right_hand)),
            ("point_left", self._detect_point_left(points, is_right_hand)),
            ("L", self._detect_L(points)),
            ("call_me", self._detect_call_me(points)),
            ("rock_on", self._detect_rock_on(points)),
            ("middle_finger", self._detect_middle_finger(points)),
            ("index_finger", self._detect_index_finger(points)),
            ("victory_sign", self._detect_victory_sign(points)),
            ("three_fingers", self._detect_three_fingers(points)),
            ("gun_hands", self._detect_gun_hands(points)),
            ("palm", self._detect_palm(points))
        ]
        
        # Return gesture with highest confidence above threshold
        best_gesture = max(gestures, key=lambda x: x[1])
        if best_gesture[1] >= self.confidence_threshold:
            return best_gesture[0]
        
        return None
    
    def _detect_handedness(self, points: np.ndarray) -> bool:
        """Detect if hand is right (True) or left (False)."""
        # Compare thumb position relative to index finger
        thumb_x = points[self.THUMB_TIP][0]
        index_x = points[self.INDEX_MCP][0]
        return thumb_x < index_x
    
    def _is_finger_extended(self, points: np.ndarray, tip_idx: int, pip_idx: int, mcp_idx: int) -> bool:
        """Check if a finger is extended based on tip-pip-mcp alignment."""
        tip = points[tip_idx]
        pip = points[pip_idx]
        mcp = points[mcp_idx]
        wrist = points[self.WRIST]
        
        # Finger is extended if tip is farther from wrist than PIP
        tip_dist = np.linalg.norm(tip - wrist)
        pip_dist = np.linalg.norm(pip - wrist)
        
        # Also check if tip is above (lower y value) pip
        return tip_dist > pip_dist * 1.1 and tip[1] < pip[1]
    
    def _is_thumb_extended(self, points: np.ndarray, is_right_hand: bool) -> bool:
        """Check if thumb is extended."""
        thumb_tip = points[self.THUMB_TIP]
        thumb_ip = points[self.THUMB_IP]
        index_mcp = points[self.INDEX_MCP]
        
        # Thumb extended if tip is far from index MCP
        dist = np.linalg.norm(thumb_tip - index_mcp)
        
        # Also check x-distance based on handedness
        x_diff = thumb_tip[0] - thumb_ip[0]
        if is_right_hand:
            return dist > 0.1 and x_diff < -0.02
        else:
            return dist > 0.1 and x_diff > 0.02
    
    def _detect_palm(self, points: np.ndarray) -> float:
        """All five fingers extended."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        thumb_ext = self._is_thumb_extended(points, is_right)
        
        extended_count = sum([index_ext, middle_ext, ring_ext, pinky_ext, thumb_ext])
        return extended_count / 5.0
    
    def _detect_index_finger(self, points: np.ndarray) -> float:
        """Only index finger extended."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        thumb_ext = self._is_thumb_extended(points, is_right)
        
        if index_ext and not middle_ext and not ring_ext and not pinky_ext and not thumb_ext:
            return 1.0
        return 0.0
    
    def _detect_victory_sign(self, points: np.ndarray) -> float:
        """Index and middle fingers extended, others folded."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        thumb_ext = self._is_thumb_extended(points, is_right)
        
        if index_ext and middle_ext and not ring_ext and not pinky_ext:
            # Check angle between index and middle to confirm V shape
            index_vec = points[self.INDEX_TIP] - points[self.INDEX_MCP]
            middle_vec = points[self.MIDDLE_TIP] - points[self.MIDDLE_MCP]
            angle = self._angle_between_vectors(index_vec, middle_vec)
            
            if angle > 15:  # At least 15 degrees separation
                return 0.9
        return 0.0
    
    def _detect_three_fingers(self, points: np.ndarray) -> float:
        """Index, middle, and ring fingers extended."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        thumb_ext = self._is_thumb_extended(points, is_right)
        
        if index_ext and middle_ext and ring_ext and not pinky_ext:
            return 0.9
        return 0.0
    
    def _detect_thumbs_up(self, points: np.ndarray) -> float:
        """Thumb extended upward, others folded."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        
        # Check if thumb is pointing up (low y value)
        thumb_tip = points[self.THUMB_TIP]
        thumb_mcp = points[self.THUMB_MCP]
        
        if not index_ext and not middle_ext and not ring_ext and not pinky_ext:
            if thumb_tip[1] < thumb_mcp[1] - 0.08:
                return 0.9
        return 0.0
    
    def _detect_thumbs_down(self, points: np.ndarray) -> float:
        """Thumb extended downward, others folded."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        
        # Check if thumb is pointing down (high y value)
        thumb_tip = points[self.THUMB_TIP]
        thumb_mcp = points[self.THUMB_MCP]
        
        if not index_ext and not middle_ext and not ring_ext and not pinky_ext:
            if thumb_tip[1] > thumb_mcp[1] + 0.05:
                return 0.9
        return 0.0
    
    def _detect_rock_on(self, points: np.ndarray) -> float:
        """Index and pinky extended, middle and ring folded."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        
        if index_ext and not middle_ext and not ring_ext and pinky_ext:
            return 0.9
        return 0.0
    
    def _detect_call_me(self, points: np.ndarray) -> float:
        """Thumb and pinky extended, others folded."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        thumb_ext = self._is_thumb_extended(points, is_right)
        
        if thumb_ext and not index_ext and not middle_ext and not ring_ext and pinky_ext:
            return 0.9
        return 0.0
    
    def _detect_L(self, points: np.ndarray) -> float:
        """Index up, thumb horizontal, others folded."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        thumb_ext = self._is_thumb_extended(points, is_right)
        
        if index_ext and thumb_ext and not middle_ext and not ring_ext and not pinky_ext:
            # Check if index and thumb are roughly perpendicular
            index_vec = points[self.INDEX_TIP] - points[self.INDEX_MCP]
            thumb_vec = points[self.THUMB_TIP] - points[self.THUMB_MCP]
            dot = abs(np.dot(index_vec, thumb_vec))
            
            if dot < 0.3:  # Nearly perpendicular
                return 0.9
        return 0.0
    
    def _detect_middle_finger(self, points: np.ndarray) -> float:
        """Only middle finger extended."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        thumb_ext = self._is_thumb_extended(points, is_right)
        
        if not index_ext and middle_ext and not ring_ext and not pinky_ext and not thumb_ext:
            return 1.0
        return 0.0
    
    def _detect_point_right(self, points: np.ndarray, is_right_hand: bool) -> float:
        """Index extended, hand oriented to the right."""
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        
        if not index_ext or middle_ext:
            return 0.0
        
        # Check hand orientation
        wrist = points[self.WRIST]
        index_mcp = points[self.INDEX_MCP]
        orientation_vec = index_mcp - wrist
        
        # Hand pointing right if x-component is significantly positive
        if orientation_vec[0] > 0.05:
            return 0.9
        return 0.0
    
    def _detect_point_left(self, points: np.ndarray, is_right_hand: bool) -> float:
        """Index extended, hand oriented to the left."""
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        
        if not index_ext or middle_ext:
            return 0.0
        
        # Check hand orientation
        wrist = points[self.WRIST]
        index_mcp = points[self.INDEX_MCP]
        orientation_vec = index_mcp - wrist
        
        # Hand pointing left if x-component is significantly negative
        if orientation_vec[0] < -0.05:
            return 0.9
        return 0.0
    
    def _detect_okay(self, points: np.ndarray) -> float:
        """Index and thumb touching in circle, others extended."""
        is_right = self._detect_handedness(points)
        
        # Check if index tip and thumb tip are close
        index_tip = points[self.INDEX_TIP]
        thumb_tip = points[self.THUMB_TIP]
        dist = np.linalg.norm(index_tip - thumb_tip)
        
        if dist < 0.04:  # Tips are touching
            # Check if other fingers are extended
            middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
            ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
            pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
            
            if middle_ext and ring_ext and pinky_ext:
                return 0.95
        return 0.0
    
    def _detect_gun_hands(self, points: np.ndarray) -> float:
        """Index and middle extended together, thumb up, others folded."""
        is_right = self._detect_handedness(points)
        
        index_ext = self._is_finger_extended(points, self.INDEX_TIP, self.INDEX_PIP, self.INDEX_MCP)
        middle_ext = self._is_finger_extended(points, self.MIDDLE_TIP, self.MIDDLE_PIP, self.MIDDLE_MCP)
        ring_ext = self._is_finger_extended(points, self.RING_TIP, self.RING_PIP, self.RING_MCP)
        pinky_ext = self._is_finger_extended(points, self.PINKY_TIP, self.PINKY_PIP, self.PINKY_MCP)
        thumb_ext = self._is_thumb_extended(points, is_right)
        
        if index_ext and middle_ext and thumb_ext and not ring_ext and not pinky_ext:
            # Check if index and middle are close together (parallel)
            index_vec = points[self.INDEX_TIP] - points[self.INDEX_MCP]
            middle_vec = points[self.MIDDLE_TIP] - points[self.MIDDLE_MCP]
            angle = self._angle_between_vectors(index_vec, middle_vec)
            
            if angle < 15:  # Fingers close together
                return 0.9
        return 0.0
    
    def _angle_between_vectors(self, v1: np.ndarray, v2: np.ndarray) -> float:
        """Calculate angle in degrees between two vectors."""
        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-6)
        cos_angle = np.clip(cos_angle, -1.0, 1.0)
        return math.degrees(math.acos(cos_angle))
