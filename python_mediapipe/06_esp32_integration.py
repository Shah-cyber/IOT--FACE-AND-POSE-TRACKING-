"""
Step 6: Python to ESP32 Integration
Sends posture validator results to ESP32 via HTTP

Requirements:
- ESP32 running esp32_full_system.ino
- ESP32 connected to laptop hotspot
- Both on same network

Usage:
1. Update ESP32_IP with your ESP32's IP address (check Serial Monitor)
2. Run this instead of 05_posture_validator_ai.py
"""

import cv2
import mediapipe as mp
import numpy as np
import requests
import json
from collections import deque

# ===== ESP32 Configuration =====
ESP32_IP = "192.168.137.114"  # Your ESP32's actual IP from Serial Monitor
ESP32_PORT = 80
ESP32_ENABLED = True  # Set to False to disable ESP32 (for testing without hardware)

# ===== MediaPipe Setup =====
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

def calculate_angle(point1, point2, point3):
    """Calculate angle between three points (point2 is vertex)."""
    a = np.array([point1['x'], point1['y']])
    b = np.array([point2['x'], point2['y']])
    c = np.array([point3['x'], point3['y']])
    
    ba = a - b
    bc = c - b
    
    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
    
    return round(np.degrees(angle), 1)

def get_landmark_coords(landmarks, landmark_index):
    """Extract x, y coordinates for a specific landmark."""
    if landmark_index < len(landmarks.landmark):
        landmark = landmarks.landmark[landmark_index]
        return {
            'x': landmark.x,
            'y': landmark.y,
            'visibility': landmark.visibility
        }
    return None

class AngleSmoother:
    """Smooths angle measurements using moving average."""
    def __init__(self, window_size=5):
        self.window_size = window_size
        self.angle_history = deque(maxlen=window_size)
    
    def smooth(self, new_angle):
        self.angle_history.append(new_angle)
        return round(np.mean(self.angle_history), 1)

class ExerciseValidator:
    """Rule-based AI for validating exercise posture."""
    
    def __init__(self, exercise_type="bicep_curl"):
        self.exercise_type = exercise_type
        self.rep_count = 0
        self.stage = None
        self.feedback = ""
        self.posture_correct = False
        self.form_quality = "Unknown"
        
        self.elbow_smoother = AngleSmoother(window_size=5)
        self.knee_smoother = AngleSmoother(window_size=5)
        self.shoulder_smoother = AngleSmoother(window_size=5)
    
    def validate_bicep_curl(self, angles):
        elbow_angle = angles.get('elbow', 180)
        shoulder_angle = angles.get('shoulder', 90)
        
        DOWN_THRESHOLD = 165
        UP_THRESHOLD = 55
        SHOULDER_MIN = 5
        SHOULDER_MAX = 35
        
        if shoulder_angle < SHOULDER_MIN:
            self.posture_correct = False
            self.feedback = "Shoulder too far back"
            self.form_quality = "Poor"
        elif shoulder_angle > SHOULDER_MAX:
            self.posture_correct = False
            self.feedback = "Don't swing!"
            self.form_quality = "Poor"
        else:
            self.posture_correct = True
            if elbow_angle < 90:
                self.feedback = "Great contraction!"
            elif elbow_angle > 150:
                self.feedback = "Perfect form!"
            else:
                self.feedback = "Good form!"
            self.form_quality = "Good"
        
        new_stage = self.stage
        if elbow_angle > DOWN_THRESHOLD:
            new_stage = "down"
        elif elbow_angle < UP_THRESHOLD and self.posture_correct:
            if self.stage == "down":
                self.rep_count += 1
            new_stage = "up"
        
        self.stage = new_stage
        
        return {
            'rep_count': self.rep_count,
            'stage': self.stage,
            'feedback': self.feedback,
            'posture_correct': self.posture_correct,
            'form_quality': self.form_quality
        }
    
    def validate(self, angles):
        if self.exercise_type == "bicep_curl":
            return self.validate_bicep_curl(angles)
        return {}

def send_to_esp32(reps, exercise, feedback, posture_good):
    """Send data to ESP32 via HTTP POST."""
    if not ESP32_ENABLED:
        return
    
    try:
        url = f"http://{ESP32_IP}:{ESP32_PORT}/feedback"
        
        payload = {
            "reps": reps,
            "exercise": exercise,
            "feedback": feedback,
            "postureGood": posture_good
        }
        
        response = requests.post(url, json=payload, timeout=0.5)
        
        if response.status_code == 200:
            print(f"✓ ESP32: {feedback}")
        else:
            print(f"✗ ESP32 Error: {response.status_code}")
            
    except requests.exceptions.Timeout:
        print("✗ ESP32 Timeout (is it connected?)")
    except requests.exceptions.ConnectionError:
        print(f"✗ ESP32 Not Found at {ESP32_IP}")
    except Exception as e:
        print(f"✗ ESP32 Error: {e}")

def run_exercise_validator_with_esp32():
    # Open webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Cannot access webcam!")
        return
    
    print("=" * 60)
    print("🤖 AI POSTURE VALIDATOR + ESP32 INTEGRATION")
    print("=" * 60)
    print()
    
    if ESP32_ENABLED:
        print(f"📡 Target ESP32: http://{ESP32_IP}:{ESP32_PORT}")
        print("⏳ Waiting for ESP32 connection... (Make sure ESP32 is powered on and connected to Hotspot)")
        
        connected = False
        while not connected:
            try:
                # Try to connect with a short timeout
                response = requests.get(f"http://{ESP32_IP}:{ESP32_PORT}/status", timeout=2)
                if response.status_code == 200:
                    print("✅ ESP32 Connected Successfully!")
                    try:
                        data = response.json()
                        print(f"   - Current Status: {data}")
                    except:
                        pass
                    connected = True
                    print()
            except requests.exceptions.ConnectionError:
                print(f"❌ Connection Failed: Cannot reach {ESP32_IP}")
                print("   - Check if ESP32 is powered on")
                print("   - Check if Laptop Hotspot is active")
                print("   - Check if IP address changed")
                action = input("   [R]etry or [S]kip ESP32? (r/s): ").strip().lower()
                if action == 's':
                    print("⚠️ Skipping ESP32 connection. Running in standalone mode.")
                    global ESP32_ENABLED
                    ESP32_ENABLED = False
                    break
            except Exception as e:
                print(f"❌ Error: {e}")
                action = input("   [R]etry or [S]kip ESP32? (r/s): ").strip().lower()
                if action == 's':
                    ESP32_ENABLED = False
                    break
    else:
        print("ESP32 Disabled (set ESP32_ENABLED = True to enable)\n")
    
    print("Choose your exercise:")
    print("  1. Bicep Curl")
    print()
    choice = input("Enter number (1): ").strip() or "1"
    
    exercise_map = {"1": "bicep_curl"}
    exercise_type = exercise_map.get(choice, "bicep_curl")
    validator = ExerciseValidator(exercise_type)
    
    print()
    print(f"✅ Starting {exercise_type.replace('_', ' ').title()} validator...")
    print("📹 Press 'q' to quit")
    print()
    
    frame_count = 0
    last_esp32_update = 0
    
    with mp_pose.Pose(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        model_complexity=1
    ) as pose:
        
        while cap.isOpened():
            ret, frame = cap.read()
            
            if not ret:
                break
            
            h, w, c = frame.shape
            
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = pose.process(image)
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
            if results.pose_landmarks:
                mp_drawing.draw_landmarks(
                    image,
                    results.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style()
                )
                
                left_shoulder = get_landmark_coords(results.pose_landmarks, 11)
                left_elbow = get_landmark_coords(results.pose_landmarks, 13)
                left_wrist = get_landmark_coords(results.pose_landmarks, 15)
                left_hip = get_landmark_coords(results.pose_landmarks, 23)
                
                angles = {}
                
                if left_shoulder and left_elbow and left_wrist:
                    raw_elbow = calculate_angle(left_shoulder, left_elbow, left_wrist)
                    angles['elbow'] = validator.elbow_smoother.smooth(raw_elbow)
                
                if left_elbow and left_shoulder and left_hip:
                    raw_shoulder = calculate_angle(left_elbow, left_shoulder, left_hip)
                    angles['shoulder'] = validator.shoulder_smoother.smooth(raw_shoulder)
                
                result = validator.validate(angles)
                
                # Send to ESP32 (throttled to avoid overload - update every 10 frames)
                if frame_count - last_esp32_update >= 10:
                    send_to_esp32(
                        result['rep_count'],
                        exercise_type,
                        result['feedback'],
                        result['posture_correct']
                    )
                    last_esp32_update = frame_count
                
                feedback_color = (0, 255, 0) if result['posture_correct'] else (0, 0, 255)
                
               # Rep counter
                cv2.putText(image, f"REPS: {result['rep_count']}", (w - 200, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                
                # Form quality
                quality_color = {
                    'Good': (0, 200, 200),
                    'Poor': (0, 0, 255),
                }.get(result.get('form_quality', 'Unknown'), (255, 255, 255))
                
                cv2.putText(image, f"Form: {result.get('form_quality', 'Unknown')}", 
                           (w - 300, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, quality_color, 2)
                
                # Stage
                cv2.putText(image, f"Stage: {result['stage'] or 'Ready'}", (20, h - 80),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                
                # Feedback
                cv2.putText(image, result['feedback'], (20, h - 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, feedback_color, 2)
                
                # ESP32 status indicator
                esp32_status = "ESP32: ON" if ESP32_ENABLED else "ESP32: OFF"
                esp32_color = (0, 255, 0) if ESP32_ENABLED else (128, 128, 128)
                cv2.putText(image, esp32_status, (20, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, esp32_color, 2)
            
            cv2.putText(image, exercise_type.replace('_', ' ').upper() + " + ESP32", (20, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            
            cv2.imshow('AI Posture Validator + ESP32', image)
            
            if cv2.waitKey(5) & 0xFF == ord('q'):
                break
            
            frame_count += 1
    
    cap.release()
    cv2.destroyAllWindows()
    print()
    print("=" * 60)
    print(f"✅ Session Complete!")
    print(f"📊 Total Reps: {validator.rep_count}")
    print("=" * 60)

if __name__ == "__main__":
    run_exercise_validator_with_esp32()
