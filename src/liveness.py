import numpy as np

class LivenessEngine:
    def __init__(self):
        # MediaPipe Face Mesh indices for Left and Right Eyes
        self.LEFT_EYE = [362, 385, 387, 263, 373, 380]
        self.RIGHT_EYE = [33, 160, 158, 133, 153, 144]
        
        # Threshold: If EAR goes below this, the eye is considered closed
        self.EAR_THRESHOLD = 0.22 
        self.BLINK_COUNTER = 0
        self.EYE_CLOSED_FRAMES = 0

    def calculate_ear(self, landmarks, eye_indices, img_w, img_h):
        """
        Calculates the Eye Aspect Ratio (EAR) to determine if eyes are open or closed.
        """
        coords = []
        for index in eye_indices:
            lm = landmarks.landmark[index]
            coords.append(np.array([lm.x * img_w, lm.y * img_h]))
        
        # Vertical distances
        v1 = np.linalg.norm(coords[1] - coords[5])
        v2 = np.linalg.norm(coords[2] - coords[4])
        
        # Horizontal distance
        h = np.linalg.norm(coords[0] - coords[3])
        
        # EAR Formula
        ear = (v1 + v2) / (2.0 * h)
        return ear

    def check_blink(self, face_landmarks, img_w, img_h):
        """
        Tracks frames to register a definitive user blink.
        """
        left_ear = self.calculate_ear(face_landmarks, self.LEFT_EYE, img_w, img_h)
        right_ear = self.calculate_ear(face_landmarks, self.RIGHT_EYE, img_w, img_h)
        
        # Average EAR for both eyes
        avg_ear = (left_ear + right_ear) / 2.0
        
        if avg_ear < self.EAR_THRESHOLD:
            self.EYE_CLOSED_FRAMES += 1
            return False, self.BLINK_COUNTER
        else:
            # If eyes were closed for at least 2 consecutive frames and are now open -> A Blink Happened!
            if self.EYE_CLOSED_FRAMES >= 2:
                self.BLINK_COUNTER += 1
                self.EYE_CLOSED_FRAMES = 0
                return True, self.BLINK_COUNTER
            self.EYE_CLOSED_FRAMES = 0
            return False, self.BLINK_COUNTER