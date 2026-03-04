"""
Step 2: MediaPipe Pose Detection (Working Version)
This script uses MediaPipe 0.10.14 with the solutions API.
Press 'q' to quit.
"""

import cv2
import mediapipe as mp

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

def run_pose_detection():
    # Open webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Cannot access webcam!")
        return
    
    print("✅ Starting MediaPipe Pose Detection...")
    print("📹 Stand 2-3 meters from camera")
    print("📹 Make sure full body is visible")
    print("📹 Press 'q' to quit")
    print()
    
    # Create pose detector
    with mp_pose.Pose(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        model_complexity=1  # 0=lite, 1=full, 2=heavy
    ) as pose:
        
        frame_count = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            
            if not ret:
                print("❌ Failed to grab frame")
                break
            
            # Convert BGR to RGB (MediaPipe uses RGB)
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # To improve performance, mark image as not writeable
            image.flags.writeable = False
            
            # Process the image and detect pose
            results = pose.process(image)
            
            # Convert back to BGR for OpenCV
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
            # Draw pose landmarks on the image
            if results.pose_landmarks:
                mp_drawing.draw_landmarks(
                    image,
                    results.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style()
                )
                
                # Display detection status
                cv2.putText(image, "POSE DETECTED", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(image, "Landmarks: 33", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Print to console every 60 frames
                if frame_count % 60 == 0:
                    print(f"✅ Frame {frame_count}: Pose detected successfully!")
                
            else:
                cv2.putText(image, "NO POSE DETECTED", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                cv2.putText(image, "Stand back from camera", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            # Display the image
            cv2.imshow('MediaPipe Pose Detection', image)
            
            # Press 'q' to quit
            if cv2.waitKey(5) & 0xFF == ord('q'):
                break
            
            frame_count += 1
    
    # Release everything
    cap.release()
    cv2.destroyAllWindows()
    print()
    print("✅ Pose detection completed!")
    print(f"📊 Total frames processed: {frame_count}")

if __name__ == "__main__":
    run_pose_detection()
