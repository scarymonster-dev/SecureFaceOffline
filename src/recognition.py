import cv2
import mediapipe as mp
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class OfflineFaceEngine:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        # Treats frames as snapshots to completely eliminate memory tracking overhead
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=True,
            max_num_faces=1,
            refine_landmarks=False, 
            min_detection_confidence=0.4,
            min_tracking_confidence=0.4
        )

    def extract_face_vector(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return None
            
        face_landmarks = results.multi_face_landmarks[0]
        
        landmark_vector = []
        for landmark in face_landmarks.landmark:
            landmark_vector.extend([landmark.x, landmark.y, landmark.z])
            
        vector_np = np.array(landmark_vector)
        norm = np.linalg.norm(vector_np)
        if norm == 0:
            return vector_np
        return vector_np / norm

    @staticmethod
    def calculate_similarity(vector1, vector2):
        v1 = vector1.reshape(1, -1)
        v2 = vector2.reshape(1, -1)
        return cosine_similarity(v1, v2)[0][0]