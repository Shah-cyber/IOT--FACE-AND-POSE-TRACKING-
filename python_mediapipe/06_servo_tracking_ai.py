import cv2
import mediapipe as mp
import numpy as np
import requests
import time
import json
import threading

# ================= CONFIGURATION =================
ESP32_IP = "192.168.137.50" # Your ESP32 IP
ESP32_PORT = 80
URL_FEEDBACK = f"http://{ESP32_IP}:{ESP32_PORT}/feedback"
CAMERA_ID = 0 # Default camera

# Exercise config (Default to Bicep Curl)
TARGET_ANGLE_UP = 160
TARGET_ANGLE_DOWN = 30
# =================================================

class PoseDetector:
    def __init__(self, mode=False, complexity=1, smooth=True, segmentation=False, detectionCon=0.5, trackCon=0.5):
        self.mpDraw = mp.solutions.drawing_utils
        self.mpPose = mp.solutions.pose
        self.pose = self.mpPose.Pose(static_image_mode=mode, model_complexity=complexity, 
                                     smooth_landmarks=smooth, enable_segmentation=segmentation, 
                                     min_detection_confidence=detectionCon, min_tracking_confidence=trackCon)

    def findPose(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.pose.process(imgRGB)
        if self.results.pose_landmarks and draw:
            self.mpDraw.draw_landmarks(img, self.results.pose_landmarks, self.mpPose.POSE_CONNECTIONS)
        return img, self.results.pose_landmarks

    def findAngle(self, img, p1, p2, p3):
        if not self.results.pose_landmarks:
            return 0
            
        landmarks = self.results.pose_landmarks.landmark
        
        x1, y1 = landmarks[p1].x, landmarks[p1].y
        x2, y2 = landmarks[p2].x, landmarks[p2].y
        x3, y3 = landmarks[p3].x, landmarks[p3].y
        
        angle = np.degrees(np.arctan2(y3 - y2, x3 - x2) - np.arctan2(y1 - y2, x1 - x2))
        if angle < 0: angle += 360
            
        return angle

# Global Variables
rep_count = 0
direction = 0 # 0 = going up, 1 = going down
form_status = "good"
feedback = "Start Exercise"
person_x = 0
frame_width = 640

def send_data_to_esp32():
    global rep_count, form_status, feedback, person_x, frame_width
    while True:
        try:
            payload = {
                "reps": rep_count,
                "form": form_status,
                "feedback": feedback,
                "x": person_x,
                "w": frame_width
            }
            requests.post(URL_FEEDBACK, json=payload, timeout=2)
        except Exception:
            pass
        
        time.sleep(0.1) 

wifi_thread = threading.Thread(target=send_data_to_esp32, daemon=True)
wifi_thread.start()

def main():
    global rep_count, direction, form_status, feedback, person_x, frame_width
    
    cap = cv2.VideoCapture(CAMERA_ID)
    detector = PoseDetector()
    
    if not cap.isOpened():
        print(f"Error: Could not open camera {CAMERA_ID}")
        return

    print("AI Tracking Started. Press 'q' to quit.")

    while True:
        success, img = cap.read()
        if not success:
            break
            
        frame_width = img.shape[1]
        frame_height = img.shape[0]
        center_x = frame_width // 2

        # Draw Center Line (Target)
        cv2.line(img, (center_x, 0), (center_x, frame_height), (255, 255, 0), 2)
        cv2.putText(img, "CENTER", (center_x - 30, 30), cv2.FONT_HERSHEY_PLAIN, 1, (255, 255, 0), 1)

        img, landmarks = detector.findPose(img)
        
        if landmarks:
            # Track Nose for camera centering
            nose = landmarks.landmark[0]
            person_x = int(nose.x * frame_width)
            
            # Draw User Position
            cv2.circle(img, (person_x, 50), 15, (0, 0, 255), cv2.FILLED)
            # Draw Line from Center to User (Error Visualizer)
            cv2.line(img, (center_x, 50), (person_x, 50), (0, 0, 255), 2)

            # Exercise Logic (Bicep Curl)
            angle = detector.findAngle(img, 12, 14, 16)
            per = np.interp(angle, (30, 160), (100, 0))
            
            if per == 100:
                if direction == 0:
                    rep_count += 0.5
                    direction = 1
                    feedback = "Down"
            if per == 0:
                if direction == 1:
                    rep_count += 0.5
                    direction = 0
                    feedback = "Up"
                    
            form_status = "good"
        else:
            feedback = "No Person"
            form_status = "bad"

        # UI Overlay
        cv2.rectangle(img, (0,0), (250, 150), (0,0,0), cv2.FILLED)
        cv2.putText(img, f'Reps: {int(rep_count)}', (20, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 3)
        cv2.putText(img, f'Msg: {feedback}', (20, 100), cv2.FONT_HERSHEY_PLAIN, 1.5, (200, 200, 200), 2)
        
        cv2.imshow("AI Assistant", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
