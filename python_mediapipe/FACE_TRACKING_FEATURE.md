# 🎯 Face Detection Camera Tracking Feature

## Overview
Added MediaPipe Face Detection to enable **face-based camera tracking** with the 180-degree servo motor. The system now tracks faces for more accurate camera positioning during exercise sessions.

## ✨ Features

### 1. **Dual Tracking System**
- **Primary**: Face Detection (MediaPipe Face Detection)
- **Fallback**: Torso Center (from Pose Detection)
- The system automatically uses face tracking when available, and falls back to torso tracking if face is not detected

### 2. **Visual Feedback**
- **Green circle**: Face tracking active
- **Cyan circle**: Torso tracking (fallback)
- **Yellow center line**: Target position for servo
- **Status text**: Shows current tracking source (FACE or TORSO)

### 3. **Servo Control**
- Face position is sent to ESP32 via HTTP POST at **10-20 Hz** (every 50-100ms)
- ESP32 uses **direct mapping + exponential smoothing** (no PID needed for camera panning)
- Servo follows face left/right automatically with smooth movement

## 🔧 Technical Details

### MediaPipe Face Detection
- **Model**: MediaPipe Face Detection (lightweight, real-time)
- **Confidence Threshold**: 0.5 (configurable)
- **Detection**: Bounding box with center X calculation

### Tracking Algorithm
```python
# Priority order:
1. Face Detection → Calculate face center X
2. If no face → Torso Center (shoulders + hips)
3. If neither → No tracking (servo stays in place)
```

### ESP32 Integration
- Tracking data sent via `/feedback` endpoint at **20 Hz** (every 50ms)
- Format: `{"x": face_center_x, "w": frame_width}`
- ESP32 uses **direct mapping + exponential smoothing** for smooth servo movement
- Deadband: 3% normalized error (prevents jitter)
- Smoothing factor: 0.45 (exponential moving average)

## 📝 Code Changes

### Added Functions
1. **`calculate_face_center(face_detection_results, frame_width)`**
   - Extracts face bounding box from MediaPipe
   - Calculates center X position in pixels
   - Returns `None` if no face detected

### Modified Sections
1. **MediaPipe Initialization**
   - Added `mp_face_detection` module
   - Face detection runs alongside pose detection

2. **Main Loop**
   - Face detection processed before pose detection
   - Tracking priority: Face → Torso → None
   - Visual indicators show tracking source

3. **ESP32 Communication**
   - Tracking data (`x`, `w`) sent every **50ms (20 Hz)** for real-time responsiveness
   - Debug logging shows tracking source and error

## 🚀 Usage

### Running the System
```bash
cd python_mediapipe
venv_312\Scripts\python.exe 05_posture_validator_ai.py --exercise bicep_curl --reps 10 --sets 1
```

### What You'll See
1. **Video Feed**:
   - Face detection boxes (if face visible)
   - Pose landmarks (for exercise validation)
   - Green/Cyan tracking circle
   - Yellow center line
   - Status text: "TRACKING (FACE)" or "TRACKING (TORSO)"

2. **Console Output**:
   ```
   [Tracking] Sending: x=320, w=640, source=face, error=0
   ```

3. **Servo Behavior**:
   - Servo smoothly follows face left/right
   - Stops when face is centered (within deadband)
   - Continues tracking during exercise

## 🎛️ Configuration

### Adjust Face Detection Sensitivity
In `05_posture_validator_ai.py`, line ~401:
```python
mp_face_detection.FaceDetection(min_detection_confidence=0.5)  # Lower = more sensitive
```

### Adjust Servo Tracking Speed
In ESP32 `tracking.cpp`:
```cpp
float alpha = 0.45f;  // Smoothing factor: 0.3 = slow/smooth, 0.7 = fast/responsive
float panRange = 60.0f;  // +/- degrees from center (adjust for servo range)
```

### Adjust Deadband (Jitter Prevention)
In ESP32 `tracking.cpp`:
```cpp
if (fabs(error) < 0.03f) return;  // 3% normalized error (increase for less sensitivity)
```

### Adjust Update Rate (Python)
In `05_posture_validator_ai.py`:
```python
if current_time - last_sent_time >= 0.05:  # 20 Hz (0.1 = 10 Hz, 0.05 = 20 Hz)
```

## 🔍 Troubleshooting

### Face Not Detected
- **Check lighting**: Face needs good lighting
- **Check distance**: Stand 1-3 meters from camera
- **Check angle**: Face should be visible (not profile)
- **System will fallback**: Automatically uses torso tracking

### Servo Not Moving
- **Check ESP32 connection**: Verify IP address in code
- **Check tracking data**: Look for `[Tracking] Sending:` messages
- **Check servo wiring**: Verify SERVO_PIN connection
- **Check serial monitor**: ESP32 should show tracking updates

### Servo Moving Too Fast/Slow
- **Adjust smoothing**: Change `alpha` value (0.3-0.7) in `tracking.cpp`
  - Lower (0.3) = slower, smoother movement
  - Higher (0.7) = faster, more responsive
- **Adjust pan range**: Change `panRange` (40-80 degrees) to control how far servo moves
- **Adjust deadband**: Change `0.03f` threshold (0.02-0.05) for sensitivity
- **Adjust update rate**: Change Python send interval (0.05-0.1 seconds)

## 📊 Performance

- **Face Detection**: ~30 FPS (on modern CPU)
- **Tracking Update Rate**: **20 Hz** (every 50ms) - Real-time responsiveness
- **Servo Response**: Smooth, exponential smoothing movement (no PID needed)
- **Latency**: ~50-100ms from face movement to servo response

## 🎯 Benefits

1. **More Accurate**: Face tracking is more precise than torso
2. **Better UX**: Camera follows user naturally
3. **Automatic Fallback**: Works even when face not visible
4. **Smooth Movement**: Exponential smoothing prevents jerky motion (simpler than PID)
5. **Real-time Response**: 20 Hz update rate feels instant
6. **Visual Feedback**: User can see tracking status

## 🔮 Future Enhancements

- [ ] Vertical tracking (tilt servo for up/down)
- [ ] Multi-face detection (track closest face)
- [ ] Face size-based distance estimation
- [ ] Smoothing filter for face position
- [ ] Calibration mode for optimal servo range

---

**Ready to use!** The face tracking is now integrated and will automatically work when you run the posture validator. 🎉
