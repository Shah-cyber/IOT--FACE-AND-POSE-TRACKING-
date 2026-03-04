# MediaPipe Pose Detection Setup Guide

## 🎯 Goal
Set up MediaPipe for real-time pose landmark detection using your webcam.

## 📋 Installation Steps

### Step 1: Install Python
Make sure you have Python 3.8+ installed:
```bash
python --version
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Navigate to this directory
cd "c:\Users\User\OneDrive\Documents\flutter projects\Project iot\python_mediapipe"

# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate

# You should see (venv) in your terminal
```

### Step 3: Install Dependencies

**For Python 3.14 users (you!), use these commands:**
```bash
# Install packages individually to avoid dependency conflicts
pip install opencv-python --no-deps
pip install mediapipe
```

**OR if you have Python 3.8-3.12:**
```bash
pip install -r requirements.txt
```

This will install:
- **mediapipe** (v0.10.30): Google's ML framework for pose detection
- **opencv-python** (v4.12.0): For webcam capture and image processing
- **numpy** (v2.3.5): For numerical operations (already installed with Python 3.14)

### Step 4: Download MediaPipe Model (Automatic)
The model will download automatically when you first run the scripts (~10MB).

## 🚀 Running the Scripts

### Test 1: Webcam Connection
```bash
python 01_test_webcam.py
```
**What to expect:** A window showing your webcam feed. Press 'q' to quit.

### Test 2: Basic Pose Detection
```bash
python 02_mediapipe_basic.py
```
**What to expect:** Your webcam feed with skeleton overlay showing detected pose landmarks.

### Test 3: Extract Landmark Data
```bash
python 03_extract_landmarks.py
```
**What to expect:** Webcam feed with landmark coordinates displayed on screen and in console.

## 📊 Understanding MediaPipe Landmarks

MediaPipe detects **33 pose landmarks**:

```
Landmark Index Map:
0  - Nose
1-10 - Face (eyes, ears, mouth)
11 - Left Shoulder
12 - Right Shoulder
13 - Left Elbow
14 - Right Elbow
15 - Left Wrist
16 - Right Wrist
23 - Left Hip
24 - Right Hip
25 - Left Knee
26 - Right Knee
27 - Left Ankle
28 - Right Ankle
```

Each landmark has:
- **x, y**: Normalized coordinates (0.0 to 1.0)
- **z**: Depth (relative to hips)
- **visibility**: Confidence score (0.0 to 1.0)

## 🔧 Troubleshooting

### Camera not working?
1. Check if another app is using the webcam
2. Try changing camera index in code:
   ```python
   cap = cv2.VideoCapture(0)  # Try 1, 2, etc.
   ```

### MediaPipe not detecting pose?
1. Ensure good lighting
2. Stand ~2-3 meters from camera
3. Full body should be visible
4. Lower `min_detection_confidence` in code

### Import errors?
```bash
# Reinstall dependencies
pip uninstall mediapipe opencv-python numpy
pip install -r requirements.txt
```

## 📚 Next Steps

After completing these tests, you'll be ready to:
1. ✅ Calculate joint angles (Step 2)
2. ✅ Build rule-based AI for posture validation
3. ✅ Create rep counter logic
4. ✅ Send data to ESP32

## 🎓 Key Concepts Learned

- [x] Install MediaPipe and OpenCV
- [x] Capture webcam feed
- [x] Detect pose landmarks in real-time
- [x] Extract individual landmark coordinates
- [x] Visualize pose skeleton

---

**Need help?** Check the MediaPipe documentation at https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker
