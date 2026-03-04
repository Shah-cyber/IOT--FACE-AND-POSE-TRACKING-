"""
Step 3: Extract Landmarks and Show Key Joint Coordinates
This script displays specific landmark positions on screen.
Press 'q' to quit.
"""

import cv2
import mediapipe as mp

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

def get_landmark_coords(landmarks, landmark_index):
    """
    Extract x, y, z coordinates for a specific landmark by index.
    
    Landmark indices (key ones for exercises):
    0: nose
    11: left_shoulder, 12: right_shoulder
    13: left_elbow, 14: right_elbow
    15: left_wrist, 16: right_wrist
    23: left_hip, 24: right_hip
    25: left_knee, 26: right_knee
    27: left_ankle, 28: right_ankle
    """
    if landmark_index < len(landmarks.landmark):
        landmark = landmarks.landmark[landmark_index]
        return {
            'x': landmark.x,
            'y': landmark.y,
            'z': landmark.z,
            'visibility': landmark.visibility
        }
    return None

def run_landmark_extraction():
    # Open webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Cannot access webcam!")
        return
    
    print("✅ Starting Landmark Extraction...")
    print("📹 Press 'q' to quit")
    print()
    
    # Create pose detector
    with mp_pose.Pose(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        model_complexity=1
    ) as pose:
        
        frame_count = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # Get frame dimensions
            h, w, c = frame.shape
            
            # Convert BGR to RGB
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            
            # Process the image
            results = pose.process(image)
            
            # Convert back to BGR
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
            # Draw landmarks
            if results.pose_landmarks:
                mp_drawing.draw_landmarks(
                    image,
                    results.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style()
                )
                
                # Extract key landmarks
                left_shoulder = get_landmark_coords(results.pose_landmarks, 11)
                left_elbow = get_landmark_coords(results.pose_landmarks, 13)
                left_wrist = get_landmark_coords(results.pose_landmarks, 15)
                left_hip = get_landmark_coords(results.pose_landmarks, 23)
                left_knee = get_landmark_coords(results.pose_landmarks, 25)
                left_ankle = get_landmark_coords(results.pose_landmarks, 27)
                
                # Display coordinates on screen
                y_pos = 30
                cv2.putText(image, "KEY LANDMARKS:", (10, y_pos),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                y_pos += 30
                if left_shoulder:
                    text = f"Shoulder: ({left_shoulder['x']:.2f}, {left_shoulder['y']:.2f})"
                    cv2.putText(image, text, (10, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    
                    # Draw a large circle on the shoulder
                    cx, cy = int(left_shoulder['x'] * w), int(left_shoulder['y'] * h)
                    cv2.circle(image, (cx, cy), 10, (0, 0, 255), -1)
                
                y_pos += 25
                if left_elbow:
                    text = f"Elbow: ({left_elbow['x']:.2f}, {left_elbow['y']:.2f})"
                    cv2.putText(image, text, (10, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    
                    cx, cy = int(left_elbow['x'] * w), int(left_elbow['y'] * h)
                    cv2.circle(image, (cx, cy), 10, (255, 0, 0), -1)
                
                y_pos += 25
                if left_wrist:
                    text = f"Wrist: ({left_wrist['x']:.2f}, {left_wrist['y']:.2f})"
                    cv2.putText(image, text, (10, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    
                    cx, cy = int(left_wrist['x'] * w), int(left_wrist['y'] * h)
                    cv2.circle(image, (cx, cy), 10, (255, 255, 0), -1)
                
                y_pos += 25
                if left_hip:
                    text = f"Hip: ({left_hip['x']:.2f}, {left_hip['y']:.2f})"
                    cv2.putText(image, text, (10, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                
                y_pos += 25
                if left_knee:
                    text = f"Knee: ({left_knee['x']:.2f}, {left_knee['y']:.2f})"
                    cv2.putText(image, text, (10, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                
                y_pos += 25
                if left_ankle:
                    text = f"Ankle: ({left_ankle['x']:.2f}, {left_ankle['y']:.2f})"
                    cv2.putText(image, text, (10, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                
                # Print to console every 60 frames
                if frame_count % 60 == 0:
                    print(f"\n=== FRAME {frame_count} LANDMARK DATA ===")
                    print(f"Shoulder: {left_shoulder}")
                    print(f"Elbow: {left_elbow}")
                    print(f"Wrist: {left_wrist}")
                    print(f"Hip: {left_hip}")
                    print(f"Knee: {left_knee}")
                    print(f"Ankle: {left_ankle}")
            
            # Display the image
            cv2.imshow('Landmark Extraction', image)
            
            if cv2.waitKey(5) & 0xFF == ord('q'):
                break
            
            frame_count += 1
    
    cap.release()
    cv2.destroyAllWindows()
    print()
    print("✅ Landmark extraction completed!")
    print(f"📊 Total frames processed: {frame_count}")

if __name__ == "__main__":
    run_landmark_extraction()
