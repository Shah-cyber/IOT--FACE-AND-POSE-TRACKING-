"""
Step 4: Calculate Joint Angles for Exercise Tracking
This script calculates angles between joints in real-time.
Perfect for tracking exercises like bicep curls, squats, etc.
Press 'q' to quit.
"""

import cv2
import mediapipe as mp
import numpy as np

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

def calculate_angle(point1, point2, point3):
    """
    Calculate angle between three points.
    point2 is the vertex (middle point).
    
    For example:
    - Elbow angle: shoulder -> elbow <- wrist
    - Knee angle: hip -> knee <- ankle
    
    Returns angle in degrees (0-180)
    """
    # Convert to numpy arrays
    a = np.array([point1['x'], point1['y']])
    b = np.array([point2['x'], point2['y']])
    c = np.array([point3['x'], point3['y']])
    
    # Calculate vectors
    ba = a - b
    bc = c - b
    
    # Calculate angle using dot product
    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
    
    # Convert to degrees
    angle_degrees = np.degrees(angle)
    
    return round(angle_degrees, 1)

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

def draw_angle_arc(image, point1, point2, point3, angle, w, h):
    """Draw an arc to visualize the angle."""
    # Convert normalized coordinates to pixel coordinates
    p1 = (int(point1['x'] * w), int(point1['y'] * h))
    p2 = (int(point2['x'] * w), int(point2['y'] * h))
    p3 = (int(point3['x'] * w), int(point3['y'] * h))
    
    # Draw lines
    cv2.line(image, p2, p1, (255, 255, 255), 2)
    cv2.line(image, p2, p3, (255, 255, 255), 2)
    
    # Draw circle at vertex
    cv2.circle(image, p2, 10, (0, 255, 255), -1)
    
    # Display angle text near the vertex
    cv2.putText(image, f"{angle}deg", 
               (p2[0] - 50, p2[1] - 20),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

def run_angle_calculation():
    # Open webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Cannot access webcam!")
        return
    
    print("✅ Starting Angle Calculation...")
    print("📐 Calculating joint angles in real-time")
    print("📹 Press 'q' to quit")
    print()
    print("🏋️ Exercises you can track:")
    print("  • Bicep Curl: Watch left elbow angle")
    print("  • Squat: Watch left knee angle")
    print("  • Shoulder Press: Watch left shoulder angle")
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
                
                # Extract landmarks for LEFT ARM (bicep curl)
                left_shoulder = get_landmark_coords(results.pose_landmarks, 11)
                left_elbow = get_landmark_coords(results.pose_landmarks, 13)
                left_wrist = get_landmark_coords(results.pose_landmarks, 15)
                
                # Extract landmarks for LEFT LEG (squat)
                left_hip = get_landmark_coords(results.pose_landmarks, 23)
                left_knee = get_landmark_coords(results.pose_landmarks, 25)
                left_ankle = get_landmark_coords(results.pose_landmarks, 27)
                
                # Calculate angles
                angles = {}
                
                # 1. LEFT ELBOW ANGLE (for bicep curl)
                if left_shoulder and left_elbow and left_wrist:
                    elbow_angle = calculate_angle(left_shoulder, left_elbow, left_wrist)
                    angles['elbow'] = elbow_angle
                    draw_angle_arc(image, left_shoulder, left_elbow, left_wrist, elbow_angle, w, h)
                
                # 2. LEFT KNEE ANGLE (for squat)
                if left_hip and left_knee and left_ankle:
                    knee_angle = calculate_angle(left_hip, left_knee, left_ankle)
                    angles['knee'] = knee_angle
                    draw_angle_arc(image, left_hip, left_knee, left_ankle, knee_angle, w, h)
                
                # 3. LEFT SHOULDER ANGLE (for shoulder press)
                if left_elbow and left_shoulder and left_hip:
                    shoulder_angle = calculate_angle(left_elbow, left_shoulder, left_hip)
                    angles['shoulder'] = shoulder_angle
                
                # Display angles on screen
                y_pos = 30
                cv2.putText(image, "JOINT ANGLES:", (w - 300, y_pos),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                y_pos += 40
                if 'elbow' in angles:
                    text = f"Elbow: {angles['elbow']} deg"
                    color = (0, 255, 0) if 30 <= angles['elbow'] <= 160 else (0, 0, 255)
                    cv2.putText(image, text, (w - 300, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                y_pos += 35
                if 'knee' in angles:
                    text = f"Knee: {angles['knee']} deg"
                    color = (0, 255, 0) if 70 <= angles['knee'] <= 170 else (0, 0, 255)
                    cv2.putText(image, text, (w - 300, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                y_pos += 35
                if 'shoulder' in angles:
                    text = f"Shoulder: {angles['shoulder']} deg"
                    cv2.putText(image, text, (w - 300, y_pos),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                # Print to console every 30 frames
                if frame_count % 30 == 0:
                    print(f"\n=== FRAME {frame_count} ANGLES ===")
                    for joint, angle in angles.items():
                        print(f"{joint.capitalize()}: {angle}°")
            
            # Display instructions
            cv2.putText(image, "Try: Bicep Curl or Squat", (10, h - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Display the image
            cv2.imshow('Joint Angle Calculation', image)
            
            if cv2.waitKey(5) & 0xFF == ord('q'):
                break
            
            frame_count += 1
    
    cap.release()
    cv2.destroyAllWindows()
    print()
    print("✅ Angle calculation completed!")
    print(f"📊 Total frames processed: {frame_count}")

if __name__ == "__main__":
    run_angle_calculation()
