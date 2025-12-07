import cv2
import numpy as np
import os
import pickle
from datetime import datetime

class FaceAuthService:
    def __init__(self):
        self.face_data_dir = 'static/face_data'
        os.makedirs(self.face_data_dir, exist_ok=True)
        
        # Load face cascade
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
    
    def capture_face(self, user_id):
        """Capture face from webcam"""
        try:
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                return {"success": False, "error": "Cannot access camera"}
            
            print("📸 Look at the camera...")
            
            faces_captured = []
            frame_count = 0
            
            while frame_count < 30:  # Capture 30 frames
                ret, frame = cap.read()
                if not ret:
                    break
                
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
                
                for (x, y, w, h) in faces:
                    face_img = gray[y:y+h, x:x+w]
                    faces_captured.append(face_img)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                cv2.imshow('Face Capture - Press Q to stop', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                
                frame_count += 1
            
            cap.release()
            cv2.destroyAllWindows()
            
            if len(faces_captured) < 10:
                return {"success": False, "error": "Not enough face data captured"}
            
            # Save face data
            face_file = os.path.join(self.face_data_dir, f"{user_id}_faces.pkl")
            with open(face_file, 'wb') as f:
                pickle.dump(faces_captured, f)
            
            return {
                "success": True,
                "message": "Face registered successfully",
                "faces_captured": len(faces_captured)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def verify_face(self, user_id):
        """Verify face against stored data"""
        try:
            face_file = os.path.join(self.face_data_dir, f"{user_id}_faces.pkl")
            
            if not os.path.exists(face_file):
                return {"success": False, "error": "No face data found. Please register first"}
            
            # Load stored faces
            with open(face_file, 'rb') as f:
                stored_faces = pickle.load(f)
            
            # Capture current face
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                return {"success": False, "error": "Cannot access camera"}
            
            print("📸 Look at the camera for verification...")
            
            verified = False
            attempts = 0
            max_attempts = 50
            
            while attempts < max_attempts:
                ret, frame = cap.read()
                if not ret:
                    break
                
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
                
                for (x, y, w, h) in faces:
                    current_face = gray[y:y+h, x:x+w]
                    
                    # Compare with stored faces
                    match_score = self.compare_faces(current_face, stored_faces)
                    
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(frame, f"Match: {match_score:.2f}%", (x, y-10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    
                    if match_score > 70:  # 70% threshold
                        verified = True
                        break
                
                cv2.imshow('Face Verification - Press Q to stop', frame)
                
                if verified or (cv2.waitKey(1) & 0xFF == ord('q')):
                    break
                
                attempts += 1
            
            cap.release()
            cv2.destroyAllWindows()
            
            if verified:
                return {
                    "success": True,
                    "verified": True,
                    "message": "Face verified successfully",
                    "confidence": match_score
                }
            else:
                return {
                    "success": False,
                    "verified": False,
                    "message": "Face verification failed"
                }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def compare_faces(self, current_face, stored_faces):
        """Compare current face with stored faces"""
        try:
            # Resize current face to match stored faces
            if len(stored_faces) == 0:
                return 0
            
            target_size = stored_faces[0].shape
            current_face_resized = cv2.resize(current_face, (target_size[1], target_size[0]))
            
            # Calculate similarity with each stored face
            similarities = []
            for stored_face in stored_faces[:10]:  # Compare with first 10
                # Normalize
                norm_current = cv2.normalize(current_face_resized, None, 0, 255, cv2.NORM_MINMAX)
                norm_stored = cv2.normalize(stored_face, None, 0, 255, cv2.NORM_MINMAX)
                
                # Calculate histogram correlation
                hist_current = cv2.calcHist([norm_current], [0], None, [256], [0, 256])
                hist_stored = cv2.calcHist([norm_stored], [0], None, [256], [0, 256])
                
                similarity = cv2.compareHist(hist_current, hist_stored, cv2.HISTCMP_CORREL)
                similarities.append(similarity)
            
            # Return average similarity as percentage
            avg_similarity = np.mean(similarities) * 100
            return avg_similarity
            
        except Exception as e:
            return 0
