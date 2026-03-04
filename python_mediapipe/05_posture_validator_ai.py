"""
Step 5: Rule-Based AI for Posture Validation (Auto-Stop Version)
This script runs a single session based on CLI arguments.
"""

import os
import sys
import argparse # [NEW]


# Suppress TensorFlow/MediaPipe logs and force CPU
os.environ['GLOG_minloglevel'] = '2'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'

import warnings
warnings.filterwarnings('ignore', category=UserWarning, module='google.protobuf')

import cv2
import mediapipe as mp
import numpy as np
from collections import deque
import requests
import time
import threading
import queue

# --- WebSocket Tracking Sender (x,w only) ---
try:
    import websocket  # websocket-client
except Exception:  # pragma: no cover
    websocket = None

# --- Async Network Handler ---
class AsyncRequestWorker:
    def __init__(self):
        self.queue = queue.Queue()
        self.response_queue = queue.Queue() # [NEW] Queue for server commands
        self.running = True
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()

    def _worker(self):
        while self.running:
            try:
                # Get request from queue (url, method, json_data)
                task = self.queue.get(timeout=0.1)
                url, method, data = task
                
                try:
                    resp = None
                    if method == 'GET':
                        resp = requests.get(url, timeout=0.5)
                    elif method == 'POST':
                        resp = requests.post(url, json=data, timeout=0.5)
                    
                    # [NEW] Check response for commands (Reset/Pause)
                    if resp and resp.status_code == 200 and resp.text:
                        try:
                            resp_data = resp.json()
                            if resp_data.get("command") == "reset":
                                self.response_queue.put("RESET")
                            elif resp_data.get("command") == "next_set": # [NEW]
                                self.response_queue.put("NEXT_SET")
                            
                            if "paused" in resp_data:
                                self.response_queue.put(("PAUSED", resp_data["paused"]))
                        except:
                            pass
                            
                except Exception as e:
                    pass # Ignore errors
                
                self.queue.task_done()
            except queue.Empty:
                continue

    def send_get(self, url):
        self.queue.put((url, 'GET', None))

    def send_post(self, url, json_data):
        # Empty queue if too full to prevent lag buildup
        if self.queue.qsize() > 2:
            try:
                self.queue.get_nowait()
            except queue.Empty:
                pass
        self.queue.put((url, 'POST', json_data))
        
    def get_events(self):
        """Get all pending events from response queue"""
        events = []
        try:
            while True:
                events.append(self.response_queue.get_nowait())
        except queue.Empty:
            pass
        return events

    def stop(self):
        self.running = False
        self.thread.join(timeout=1.0)

# Global Network Worker
network_worker = AsyncRequestWorker()
ESP32_IP = "192.168.137.50"


class WsTrackerSender:
    """
    Dedicated tracking channel (x,w) over WebSocket.
    - Minimal logging (connection status only)
    - Auto-reconnect with backoff
    - Does NOT touch Firestore/session logging flow (HTTP stays unchanged)
    """

    def __init__(self, ws_url: str, reconnect_cooldown_s: float = 1.0):
        self.ws_url = ws_url
        self.reconnect_cooldown_s = reconnect_cooldown_s
        self._ws = None
        self._connected = False
        self._last_attempt_ts = 0.0

    def connect(self) -> bool:
        if websocket is None:
            # Don't spam; caller may keep running without WS.
            return False

        now = time.time()
        if self._connected and self._ws is not None:
            return True
        if (now - self._last_attempt_ts) < self.reconnect_cooldown_s:
            return False

        self._last_attempt_ts = now
        try:
            self._ws = websocket.create_connection(self.ws_url, timeout=0.5)
            self._connected = True
            print(f"[WS] Tracking connected: {self.ws_url}")
            return True
        except Exception:
            if self._connected:
                print("[WS] Tracking disconnected")
            self._connected = False
            self._ws = None
            return False

    def send_tracking(self, x: int, w: int) -> None:
        if x is None or w is None:
            return
        if not self.connect():
            return
        try:
            self._ws.send(f'{{"x":{int(x)},"w":{int(w)}}}')
        except Exception:
            # Mark disconnected; reconnect will happen on next calls.
            if self._connected:
                print("[WS] Tracking disconnected")
            self._connected = False
            try:
                if self._ws is not None:
                    self._ws.close()
            except Exception:
                pass
            self._ws = None

    def close(self) -> None:
        try:
            if self._ws is not None:
                self._ws.close()
        except Exception:
            pass
        if self._connected:
            print("[WS] Tracking disconnected")
        self._ws = None
        self._connected = False

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Initialize MediaPipe Face Detection
mp_face_detection = mp.solutions.face_detection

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

def calculate_torso_center(landmarks, frame_width):
    """
    Calculate the center X position of the torso using shoulders and hips.
    More stable than using a single point like nose.
    
    Returns: x_center in pixels, or None if landmarks not visible
    """
    # MediaPipe landmark indices:
    # 11 = LEFT_SHOULDER
    # 12 = RIGHT_SHOULDER  
    # 23 = LEFT_HIP
    # 24 = RIGHT_HIP
    
    left_shoulder = get_landmark_coords(landmarks, 11)
    right_shoulder = get_landmark_coords(landmarks, 12)
    left_hip = get_landmark_coords(landmarks, 23)
    right_hip = get_landmark_coords(landmarks, 24)
    
    # Collect valid landmarks
    valid_points = []
    if left_shoulder and left_shoulder['visibility'] > 0.5:
        valid_points.append(left_shoulder['x'] * frame_width)
    if right_shoulder and right_shoulder['visibility'] > 0.5:
        valid_points.append(right_shoulder['x'] * frame_width)
    if left_hip and left_hip['visibility'] > 0.5:
        valid_points.append(left_hip['x'] * frame_width)
    if right_hip and right_hip['visibility'] > 0.5:
        valid_points.append(right_hip['x'] * frame_width)
    
    if len(valid_points) >= 2:  # Need at least 2 points for stability
        x_center = int(sum(valid_points) / len(valid_points))
        return x_center
    return None

def calculate_face_center(face_detection_results, frame_width):
    """Simple: Return center X of first detected face. No filtering."""
    if not face_detection_results or not face_detection_results.detections:
        return None
    
    # Just take ANY detection - no filtering
    bbox = face_detection_results.detections[0].location_data.relative_bounding_box
    face_center_x = (bbox.xmin + bbox.width / 2.0) * frame_width
    return int(face_center_x)


class AngleSmoother:
    """Smooths angle measurements using moving average to reduce jitter."""
    
    def __init__(self, window_size=5):
        self.window_size = window_size
        self.angle_history = deque(maxlen=window_size)
    
    def smooth(self, new_angle):
        """Add new angle and return smoothed value."""
        self.angle_history.append(new_angle)
        return round(np.mean(self.angle_history), 1)
    
    def reset(self):
        """Clear history."""
        self.angle_history.clear()

class ExerciseValidator:
    """Rule-based AI for validating exercise posture with biomechanically correct thresholds."""
    
    def __init__(self, exercise_type="bicep_curl"):
        self.exercise_type = exercise_type
        self.rep_count = 0
        self.stage = None
        self.feedback = ""
        self.posture_correct = False
        self.form_quality = "Unknown"
        self.is_paused = False # [NEW]
        
        # Angle smoothers
        self.elbow_smoother = AngleSmoother(window_size=5)
        self.knee_smoother = AngleSmoother(window_size=5)
        self.shoulder_smoother = AngleSmoother(window_size=5)
        
        # State consistency tracking (require 3 frames before changing state)
        self.state_counter = 0
        self.pending_stage = None
        
    def is_in_range(self, value, min_val, max_val, tolerance=5):
        """Check if value is in range with tolerance."""
        return (min_val - tolerance) <= value <= (max_val + tolerance)
    
    def validate_bicep_curl(self, angles, landmarks=None):
        """
        Improved bicep curl validation with:
        - Standing detection (not sitting)
        - Visibility checks for key points
        - Full range of motion requirement
        - Stricter rep counting
        """
        elbow_angle = angles.get('elbow', 180)
        shoulder_angle = angles.get('shoulder', 90)
        knee_angle = angles.get('knee', 180)  # For standing detection
        
        # THRESHOLDS
        DOWN_THRESHOLD = 165  # Fully extended
        UP_THRESHOLD = 55     # Fully contracted
        SHOULDER_MIN = 5       # Shoulder stability min
        SHOULDER_MAX = 35      # Shoulder stability max
        STANDING_KNEE_MIN = 160  # Knee angle when standing (straight leg)
        MIN_VISIBILITY = 0.5   # Minimum visibility for key points
        
        # [NEW] Check if key points are visible (shoulder, elbow, wrist)
        points_visible = True
        if landmarks:
            left_shoulder = get_landmark_coords(landmarks, 11)
            left_elbow = get_landmark_coords(landmarks, 13)
            left_wrist = get_landmark_coords(landmarks, 15)
            
            if not (left_shoulder and left_shoulder.get('visibility', 0) > MIN_VISIBILITY):
                points_visible = False
                self.posture_correct = False
                self.feedback = "[!] Shoulder not visible"
                self.form_quality = "Poor"
            elif not (left_elbow and left_elbow.get('visibility', 0) > MIN_VISIBILITY):
                points_visible = False
                self.posture_correct = False
                self.feedback = "[!] Elbow not visible"
                self.form_quality = "Poor"
            elif not (left_wrist and left_wrist.get('visibility', 0) > MIN_VISIBILITY):
                points_visible = False
                self.posture_correct = False
                self.feedback = "[!] Wrist not visible"
                self.form_quality = "Poor"
        
        # [NEW] Check if person is standing (not sitting)
        is_standing = knee_angle >= STANDING_KNEE_MIN
        
        if not is_standing:
            self.posture_correct = False
            self.feedback = "[!] Please stand up for bicep curls"
            self.form_quality = "Poor"
            return {
                'rep_count': self.rep_count,
                'stage': self.stage,
                'feedback': self.feedback,
                'posture_correct': self.posture_correct,
                'form_quality': self.form_quality
            }
        
        # Check shoulder stability (only if points are visible and standing)
        if not points_visible:
            return {
                'rep_count': self.rep_count,
                'stage': self.stage,
                'feedback': self.feedback,
                'posture_correct': self.posture_correct,
                'form_quality': self.form_quality
            }
        
        if shoulder_angle < SHOULDER_MIN:
            self.posture_correct = False
            self.feedback = "[!] Shoulder too far back"
            self.form_quality = "Poor"
        elif shoulder_angle > SHOULDER_MAX:
            self.posture_correct = False
            self.feedback = "[!] Don't swing - use bicep only!"
            self.form_quality = "Poor"
        else:
            self.posture_correct = True
            if elbow_angle < 90:
                self.feedback = "[OK] Great contraction!"
            elif elbow_angle > 150:
                self.feedback = "[OK] Perfect form - full extension!"
            else:
                self.feedback = "[OK] Good form!"
            self.form_quality = "Good"
        
        # [IMPROVED] Rep counting with stricter requirements
        # Must go from fully extended (>165°) to fully contracted (<55°)
        # AND maintain good posture throughout
        new_stage = self.stage
        
        # Initialize tracking variables if needed
        if not hasattr(self, 'min_elbow_angle'):
            self.min_elbow_angle = 180
        if not hasattr(self, 'max_elbow_angle'):
            self.max_elbow_angle = 0
        if not hasattr(self, 'start_angle'):
            self.start_angle = 180
        
        # State machine for rep counting
        if elbow_angle > DOWN_THRESHOLD and self.posture_correct:
            # Fully extended position - this is the START of a rep
            if self.stage != "down":
                # Just entered "down" position - record starting angle
                self.start_angle = elbow_angle
                self.min_elbow_angle = elbow_angle
                self.max_elbow_angle = elbow_angle
            new_stage = "down"
        elif elbow_angle < UP_THRESHOLD and self.posture_correct:
            # Fully contracted position - this is the END of a rep
            if self.stage == "down":
                # We completed a full rep: down -> up
                # Calculate range of motion (from start to minimum angle reached)
                range_of_motion = self.start_angle - self.min_elbow_angle
                if range_of_motion >= 100:  # At least 100° range of motion (165° to 55° = 110°)
                    self.rep_count += 1
                    # ASYNC Call - Non-blocking
                    network_worker.send_get(f"http://{ESP32_IP}/rep")
                    self.feedback = f"[✓] Rep {self.rep_count} - Full range!"
                else:
                    self.feedback = "[!] Incomplete range - extend fully!"
            # Update min angle during contraction
            self.min_elbow_angle = min(self.min_elbow_angle, elbow_angle)
            new_stage = "up"
        elif self.posture_correct:
            # In between positions - track min/max angles
            if self.stage == "down":
                # Moving from down to up - track minimum (most contracted)
                self.min_elbow_angle = min(self.min_elbow_angle, elbow_angle)
            elif self.stage == "up":
                # Moving from up to down - track maximum (most extended)
                self.max_elbow_angle = max(self.max_elbow_angle, elbow_angle)
        elif not self.posture_correct:
            # Bad posture - reset stage to prevent counting
            new_stage = None
            self.min_elbow_angle = 180
            self.max_elbow_angle = 0
            self.start_angle = 180
        
        self.stage = new_stage
        
        return {
            'rep_count': self.rep_count,
            'stage': self.stage,
            'feedback': self.feedback,
            'posture_correct': self.posture_correct,
            'form_quality': self.form_quality
        }
    
    def validate_squat(self, angles):
        knee_angle = angles.get('knee', 180)
        
        STANDING_THRESHOLD = 165
        PARALLEL_MIN = 85
        PARALLEL_MAX = 100
        DEEP_MIN = 60
        DEEP_MAX = 85
        
        if knee_angle > STANDING_THRESHOLD:
            self.posture_correct = True
            self.feedback = "✅ Standing - ready to squat"
            self.form_quality = "Good"
        elif knee_angle >= PARALLEL_MIN and knee_angle <= PARALLEL_MAX:
            self.posture_correct = True
            self.feedback = "✅ Perfect parallel depth!"
            self.form_quality = "Excellent"
        elif knee_angle >= DEEP_MIN and knee_angle < PARALLEL_MIN:
            self.posture_correct = True
            self.feedback = "✅ Deep squat - great mobility!"
            self.form_quality = "Excellent"
        elif knee_angle < DEEP_MIN:
            self.posture_correct = False
            self.feedback = "⚠️ Too deep - protect your knees!"
            self.form_quality = "Risky"
        elif knee_angle > PARALLEL_MAX and knee_angle < 140:
            self.posture_correct = False
            self.feedback = "⚠️ Go deeper - not parallel yet"
            self.form_quality = "Needs Improvement"
        else:
            self.posture_correct = True
            self.feedback = "✅ Transitioning"
            self.form_quality = "Good"
        
        new_stage = self.stage
        if knee_angle > STANDING_THRESHOLD:
            new_stage = "standing"
        elif knee_angle < PARALLEL_MAX:
            if self.stage == "standing":
                self.rep_count += 1
                 # ASYNC Call
                network_worker.send_get(f"http://{ESP32_IP}/rep")
            new_stage = "squat"
        
        self.stage = new_stage
        return {
            'rep_count': self.rep_count,
            'stage': self.stage,
            'feedback': self.feedback,
            'posture_correct': self.posture_correct,
            'form_quality': self.form_quality
        }
    
    def validate_shoulder_press(self, angles):
        elbow_angle = angles.get('elbow', 180)
        
        DOWN_MIN = 80
        DOWN_MAX = 95
        UP_THRESHOLD = 160
        
        if elbow_angle >= DOWN_MIN and elbow_angle <= DOWN_MAX:
            self.posture_correct = True
            self.feedback = "✅ Perfect starting position!"
            self.form_quality = "Excellent"
        elif elbow_angle > UP_THRESHOLD:
            self.posture_correct = True
            self.feedback = "✅ Full lockout!"
            self.form_quality = "Excellent"
        elif elbow_angle < DOWN_MIN:
            self.posture_correct = False
            self.feedback = "⚠️ Lower the weight to shoulder level"
            self.form_quality = "Needs Adjustment"
        else:
            self.posture_correct = True
            self.feedback = "✅ Pressing"
            self.form_quality = "Good"
        
        new_stage = self.stage
        if elbow_angle > UP_THRESHOLD:
            new_stage = "up"
        elif self.is_in_range(elbow_angle, DOWN_MIN, DOWN_MAX, tolerance=10):
            if self.stage == "up":
                self.rep_count += 1
                 # ASYNC Call
                network_worker.send_get(f"http://{ESP32_IP}/rep")
            new_stage = "down"
        
        self.stage = new_stage
        return {
            'rep_count': self.rep_count,
            'stage': self.stage,
            'feedback': self.feedback,
            'posture_correct': self.posture_correct,
            'form_quality': self.form_quality
        }
    
    def validate(self, angles, landmarks=None):
        """
        Main validation function that routes to specific exercise validators.
        landmarks parameter is passed for visibility checks.
        """
        if self.exercise_type == "bicep_curl":
            return self.validate_bicep_curl(angles, landmarks)
        elif self.exercise_type == "squat":
            return self.validate_squat(angles)
        elif self.exercise_type == "shoulder_press":
            return self.validate_shoulder_press(angles)
        else:
            return {
                'rep_count': 0, 'stage': None, 'feedback': "Unknown", 'posture_correct': False, 'form_quality': "Unknown"
            }

def run_exercise_validator():
    # Parse CLI Arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("--exercise", type=str, default="bicep_curl", help="Exercise type")
    parser.add_argument("--reps", type=int, default=10, help="Target repetitions")
    parser.add_argument("--sets", type=int, default=1, help="Target sets")
    parser.add_argument("--ip", type=str, default="192.168.137.50", help="ESP32 IP Address") # [NEW]
    args = parser.parse_args()
    
    target_reps = args.reps
    target_sets = args.sets
    exercise_type = args.exercise
    global ESP32_IP
    ESP32_IP = args.ip # [NEW] Set global IP
    
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    if not cap.isOpened():
        print("❌ Error: Cannot access webcam!")
        return
    
    # [NEW] Create resizable window that can be maximized/minimized
    window_name = 'AI Posture Validator - Session Mode'
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)  # WINDOW_NORMAL = resizable, maximizable
    # Set initial window size (optional - user can resize/maximize)
    cv2.resizeWindow(window_name, 1280, 720)  # Start at 1280x720, user can maximize
    
    print("=" * 60)
    print("🤖 AI POSTURE VALIDATOR - SESSION MODE")
    print(f"🎯 Goal: {target_sets} Sets x {target_reps} Reps of {exercise_type}")
    print("=" * 60)
    
    validator = ExerciseValidator(exercise_type)
    current_set = 1
    total_reps_done = 0
    in_rest_mode = False
    rest_start_time = 0  # [NEW] Track when rest started for countdown
    REST_DURATION = 15   # [NEW] 15 seconds rest between sets
    last_feedback_sent_time = 0
    last_tracking_sent_time = 0.0
    tracker_ws = WsTrackerSender(f"ws://{ESP32_IP}:81")
    
    # [NEW] Target lock variables - hold last known position for smooth tracking
    last_x = None
    last_w = None
    last_seen_time = 0
    HOLD_SECONDS = 0.5  # Hold target for 500ms after detection drops
    
    # [NEW] Face gate variables - prevent false pose validation when no face detected
    FACE_GATE_CONF = 0.6  # Minimum confidence for face detection to enable pose validation
    FACE_MISS_TIMEOUT = 0.5  # Timeout to prevent flickering (0.5s)
    last_face_time = 0
    face_ok = False
    last_face_log_time = 0  # Throttle logging to max once per second

    with mp_pose.Pose(min_detection_confidence=0.1, min_tracking_confidence=0.1, model_complexity=0) as pose, \
         mp_face_detection.FaceDetection(min_detection_confidence=0.1) as face_detection:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break
            
            # [FIX] Flip frame horizontally for mirror view (fixes directional confusion)
            frame = cv2.flip(frame, 1)
            
            # [NEW] Check for Network Events (Reset/Pause/NextSet)
            events = network_worker.get_events()
            for event in events:
                if event == "RESET":
                    print("🔄 Resetting Counter via Remote Command")
                    validator.rep_count = 0
                elif event == "NEXT_SET":
                    # [FIX] Always process NEXT_SET, don't check in_rest_mode condition
                    print(f"💪 Starting Set {current_set + 1} (triggered by timer)")
                    current_set += 1
                    validator.rep_count = 0
                    in_rest_mode = False
                    rest_start_time = 0  # Reset rest timer
                elif isinstance(event, tuple) and event[0] == "PAUSED":
                    is_paused = event[1]
                    if is_paused != validator.is_paused:
                        print(f"⏯️ System {'PAUSED' if is_paused else 'RESUMED'}")
                        validator.is_paused = is_paused
            
            # [NEW] Auto-start next set after REST_DURATION seconds (fallback if event missed)
            if in_rest_mode and rest_start_time > 0:
                elapsed_rest = time.time() - rest_start_time
                if elapsed_rest >= REST_DURATION:
                    print(f"💪 Auto-starting Set {current_set + 1} (timeout fallback)")
                    current_set += 1
                    validator.rep_count = 0
                    in_rest_mode = False
                    rest_start_time = 0
                        
            # [NEW] Check for Set Completion
            if not in_rest_mode and validator.rep_count >= target_reps:
                total_reps_done += target_reps
                if current_set < target_sets:
                    print(f"\n☕ Set {current_set} Complete! Rest for {REST_DURATION}s...")
                    in_rest_mode = True
                    rest_start_time = time.time()  # [NEW] Start rest countdown
                else:
                    print("\n🎉 ALL SETS COMPLETE! Session Done.")
                    # Log History
                    # [DISABLED] Duplicate logging - Web UI handles this with sensor data
                    # try:
                    #     log_data = {
                    #         "exercise": exercise_type,
                    #         "sets": target_sets,
                    #         "reps": target_reps,
                    #         "total_reps": total_reps_done
                    #     }
                    #     requests.post(f"http://127.0.0.1:5000/log_session", json=log_data, timeout=1.0)
                    # except Exception as e:
                    #     print(f"Log Error: {e}")

                    # Send final "DONE" status to ESP32 (with multiple attempts to ensure it's received)
                    # Send completion message 5 times with delays to ensure ESP32 receives it
                    print("🎉 SESSION COMPLETE! Sending completion status to ESP32...")
                    for attempt in range(5):
                        try:
                            payload = {
                                "reps": validator.rep_count,
                                "set": current_set,
                                "sets_total": target_sets,
                                "exercise": exercise_type,
                                "feedback": "🎉 SESSION COMPLETE!",
                                "postureGood": True,
                                "session_done": True,
                                "paused": False,
                                "rest": False,
                                "rest_remaining": 0
                            }
                            # [IMPORTANT] Do NOT include tracking data when session completes
                            # This allows the servo to return to center position (90°)
                            # The ESP32 will call returnToCenter() when session_done is detected
                            
                            response = requests.post(f"http://{ESP32_IP}/feedback", json=payload, timeout=2.0)
                            if response.status_code == 200:
                                print(f"✅ Success message sent to ESP32 (attempt {attempt + 1}/5)")
                            else:
                                print(f"⚠️ ESP32 returned status {response.status_code} (attempt {attempt + 1}/5)")
                        except Exception as e:
                            print(f"⚠️ Failed to send completion status (attempt {attempt + 1}/5): {e}")
                        time.sleep(0.3)  # Wait between attempts (reduced from 0.5s)
                    
                    # Keep showing completion screen for a few seconds to allow ESP32 to process
                    print("Displaying completion screen for 5 seconds...")
                    time.sleep(5)
                    break

            h, w, c = frame.shape
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            
            # [NEW] Process face detection FIRST to check face gate before pose detection
            face_results = face_detection.process(image)
            
            # [NEW] Face Gate: Check face detection confidence and update face_ok status
            current_time = time.time()
            best_face_score = 0.0
            
            if face_results and face_results.detections:
                # Find best face detection score
                for detection in face_results.detections:
                    score = detection.score[0] if hasattr(detection.score, '__len__') else detection.score
                    if score > best_face_score:
                        best_face_score = score
                
                # Update face_ok based on confidence threshold
                if best_face_score >= FACE_GATE_CONF:
                    face_ok = True
                    last_face_time = current_time
                else:
                    # Face detected but low confidence - check timeout
                    if current_time - last_face_time <= FACE_MISS_TIMEOUT:
                        face_ok = True  # Still within timeout window
                    else:
                        face_ok = False
            else:
                # No face detected - check timeout
                if current_time - last_face_time <= FACE_MISS_TIMEOUT:
                    face_ok = True  # Still within timeout window
                else:
                    face_ok = False
            
            # Log face gate status (max once per second)
            if current_time - last_face_log_time >= 1.0:
                if face_ok:
                    if best_face_score >= FACE_GATE_CONF:
                        print(f"[Face Gate] ACTIVE - Score: {best_face_score:.2f}")
                else:
                    print(f"[Face Gate] STANDBY - No face detected (timeout: {FACE_MISS_TIMEOUT}s)")
                last_face_log_time = current_time
            
            # [NEW] Only process pose detection when face_ok is True
            # This prevents false pose detection on background when no person is present
            pose_results = None
            if face_ok:
                pose_results = pose.process(image)
            # When face_ok is False, pose_results remains None - no pose processing occurs
            
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            # [NEW] Initialize tracking variables - prioritize face, fallback to torso
            tracking_center_x = None
            tracking_source = None  # "face" or "torso"

            # [NEW] Face Detection for Camera Tracking (only if face_ok)
            if face_results and face_results.detections and face_ok:
                # Draw face detection boxes
                for detection in face_results.detections:
                    mp_drawing.draw_detection(image, detection)
                
                # Calculate face center for tracking
                face_center_x = calculate_face_center(face_results, w)
                if face_center_x is not None:
                    tracking_center_x = face_center_x
                    tracking_source = "face"
            
            # Pose Detection for Exercise Validation - ONLY when face_ok is True
            if pose_results and pose_results.pose_landmarks and face_ok:
                for idx in range(11): pose_results.pose_landmarks.landmark[idx].visibility = 0.0

                mp_drawing.draw_landmarks(image, pose_results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style())
                
                landmarks = pose_results.pose_landmarks
                left_shoulder = get_landmark_coords(landmarks, 11)
                left_elbow = get_landmark_coords(landmarks, 13)
                left_wrist = get_landmark_coords(landmarks, 15)
                left_hip = get_landmark_coords(landmarks, 23)
                left_knee = get_landmark_coords(landmarks, 25)
                left_ankle = get_landmark_coords(landmarks, 27)
                
                # [NEW] Calculate torso center as fallback for camera tracking (only if face_ok)
                if tracking_center_x is None and face_ok:
                    torso_center_x = calculate_torso_center(landmarks, w)
                    if torso_center_x is not None:
                        tracking_center_x = torso_center_x
                        tracking_source = "torso"
                
                # [NEW] Pose validation runs here (face_ok is already guaranteed by outer if condition)
                # This prevents false detection from background/house when no person is present
                angles = {}
                if left_shoulder and left_elbow and left_wrist:
                    angles['elbow'] = validator.elbow_smoother.smooth(calculate_angle(left_shoulder, left_elbow, left_wrist))
                if left_hip and left_knee and left_ankle:
                    angles['knee'] = validator.knee_smoother.smooth(calculate_angle(left_hip, left_knee, left_ankle))
                if left_elbow and left_shoulder and left_hip:
                    angles['shoulder'] = validator.shoulder_smoother.smooth(calculate_angle(left_elbow, left_shoulder, left_hip))
                
                # [FIX]: Skip validation if resting or paused
                if not in_rest_mode and not validator.is_paused:
                    # [NEW] Pass landmarks for visibility checks
                    result = validator.validate(angles, landmarks)
                    feedback_msg = result['feedback']
                    feedback_color = (0, 255, 0) if result['posture_correct'] else (0, 0, 255)
                else:
                    # Keep old state but don't count reps
                    feedback_msg = "RESTING..." if in_rest_mode else "PAUSED"
                    feedback_color = (255, 255, 0)
                
                # [NEW] Update target lock: store last known position when target detected (only if face_ok)
                if tracking_center_x is not None and face_ok:
                    last_x = tracking_center_x
                    last_w = w
                    last_seen_time = current_time
                
                # Draw UI
                # Overlays
                if in_rest_mode:
                    overlay = image.copy()
                    cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
                    cv2.addWeighted(overlay, 0.8, image, 0.2, 0, image)
                    cv2.putText(image, "REST MODE", (w//2 - 120, h//2 - 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
                    
                    # [FIX] Show countdown timer instead of button instruction
                    if rest_start_time > 0:
                        remaining = max(0, REST_DURATION - int(time.time() - rest_start_time))
                        cv2.putText(image, f"Next set in: {remaining}s", (w//2 - 130, h//2 + 20), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
                    else:
                        cv2.putText(image, "Starting next set...", (w//2 - 150, h//2 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 1)
                elif validator.is_paused:
                    overlay = image.copy()
                    cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
                    cv2.addWeighted(overlay, 0.7, image, 0.3, 0, image)
                    cv2.putText(image, "PAUSED", (w//2 - 100, h//2), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 3)

                # Goal Progress
                cv2.putText(image, f"SET: {current_set} / {target_sets}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
                cv2.putText(image, f"REPS: {validator.rep_count} / {target_reps}", (w - 300, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                
                # Show feedback (respects rest/pause/standby states)
                if not in_rest_mode and not validator.is_paused:
                    cv2.putText(image, feedback_msg, (20, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, feedback_color, 2)
            else:
                # No pose landmarks detected - show standby if face_ok is False
                if not face_ok:
                    feedback_msg = "NO FACE - STANDBY"
                    feedback_color = (0, 165, 255)  # Orange color for standby
                    cv2.putText(image, feedback_msg, (20, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, feedback_color, 2)
            
            # [NEW] Draw tracking visualization (face or torso) - only when face_ok
            if tracking_center_x is not None and face_ok:
                center_x = w // 2
                # Draw center line (target)
                cv2.line(image, (center_x, 0), (center_x, h), (255, 255, 0), 2)
                # Draw person position (face or torso)
                color = (0, 255, 0) if tracking_source == "face" else (0, 255, 255)  # Green for face, Cyan for torso
                cv2.circle(image, (tracking_center_x, h // 2), 15, color, cv2.FILLED)
                # Draw line from center to person (error indicator)
                cv2.line(image, (center_x, h // 2), (tracking_center_x, h // 2), color, 2)
                # Show tracking status with source
                status_text = f"TRACKING ({tracking_source.upper()})"
                cv2.putText(image, status_text, (w - 200, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            elif not face_ok:
                # Face gate closed - show standby status
                cv2.putText(image, "STANDBY - NO FACE", (w - 220, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
            else:
                # No person detected but face_ok is True (shouldn't happen often)
                cv2.putText(image, "NO PERSON", (w - 150, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            # --- Tracking (WebSocket): x,w only @ 10–20 Hz ---
            current_time = time.time()
            if current_time - last_tracking_sent_time >= 0.05:  # 20 Hz
                    time_since_last_seen = current_time - last_seen_time
                    if face_ok:
                        if tracking_center_x is not None:
                            tracker_ws.send_tracking(tracking_center_x, w)
                        elif last_x is not None and time_since_last_seen <= HOLD_SECONDS:
                            tracker_ws.send_tracking(last_x, last_w)
                        # Else: send nothing (ESP32 will timeout >500ms and center)
                    last_tracking_sent_time = current_time

            # Send session/state feedback (HTTP) at low/normal rate (tracking removed)
            if current_time - last_feedback_sent_time >= 0.2:  # 5 Hz
                    # [NEW] Calculate remaining rest time for sync
                    rest_remaining = 0
                    if in_rest_mode and rest_start_time > 0:
                        rest_remaining = max(0, REST_DURATION - int(current_time - rest_start_time))
                    
                    # Determine feedback message (respects rest/pause/standby states)
                    if in_rest_mode:
                        feedback_text = "RESTING..."
                    elif validator.is_paused:
                        feedback_text = "PAUSED"
                    elif not face_ok:
                        feedback_text = "NO FACE - STANDBY"
                    else:
                        feedback_text = validator.feedback
                    
                    payload = {
                        "reps": validator.rep_count,
                        "set": current_set,
                        "sets_total": target_sets,
                        "exercise": exercise_type,
                        "feedback": feedback_text,
                        "postureGood": validator.posture_correct if face_ok else False,  # Posture is only good when face is detected
                        "rest": in_rest_mode,
                        "rest_remaining": rest_remaining  # [NEW] Synced timer
                    }
                    network_worker.send_post(f"http://{ESP32_IP}/feedback", payload)
                    last_feedback_sent_time = current_time

            cv2.imshow(window_name, image)  # Use the named window
            if cv2.waitKey(5) & 0xFF == ord('q'):
                break
    
    network_worker.stop()
    tracker_ws.close()
    cap.release()
    cv2.destroyAllWindows()
    print(f"✅ Session Complete! Final Reps: {validator.rep_count}")

if __name__ == "__main__":
    run_exercise_validator()
