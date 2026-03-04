"""
Step 1: Test Webcam Connection
This script simply opens your webcam and displays the video feed.
Press 'q' to quit.
"""

import cv2

def test_webcam():
    # Try to open the default webcam (index 0)
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Cannot access webcam!")
        print("💡 Try changing the camera index (0, 1, 2...)")
        return
    
    print("✅ Webcam opened successfully!")
    print("📹 Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Failed to grab frame")
            break
        
        # Display the frame
        cv2.imshow('Webcam Test', frame)
        
        # Press 'q' to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Release everything
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Webcam test completed!")

if __name__ == "__main__":
    test_webcam()
