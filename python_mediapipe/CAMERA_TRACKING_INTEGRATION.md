# Camera Tracking Integration Guide

## ✅ What Was Added

### 1. **Python Side (05_posture_validator_ai.py)**

#### New Function: `calculate_torso_center()`
- Calculates the center X position of the user's torso using:
  - Left Shoulder (landmark 11)
  - Right Shoulder (landmark 12)
  - Left Hip (landmark 23)
  - Right Hip (landmark 24)
- **Why torso instead of nose?** Torso is more stable during exercise movements
- Returns `None` if not enough landmarks are visible (visibility > 0.5)

#### Visual Feedback
- **Yellow center line**: Target position (frame center)
- **Cyan circle**: Current person position (torso center)
- **Cyan line**: Error indicator (distance from center)
- **"TRACKING" text**: Shows when person is detected
- **"NO PERSON" text**: Shows when no person detected

#### Data Transmission
- Sends `x` (torso center X in pixels) and `w` (frame width) to ESP32
- Only sends tracking data when person is detected
- Updates at ~5 Hz (every 200ms) - same rate as posture feedback

---

### 2. **ESP32 Side (tracking.cpp)**

#### Improved PID Control
- **Proportional (P)**: `Kp = 0.08` - Main tracking response
- **Integral (I)**: `Ki = 0.00` - Disabled (prevents windup)
- **Derivative (D)**: `Kd = 0.05` - Smooths movement, reduces overshoot

#### Features
- **Adaptive deadband**: 5% of frame width (prevents jitter)
- **Anti-windup**: Resets integral when in deadband
- **Smooth movement**: 15% output per update (prevents overshoot)
- **Angle limits**: Constrained to 0-180 degrees

#### How It Works
1. Receives `x` (person position) and `w` (frame width) from Python
2. Calculates error: `error = (w/2) - x`
3. Applies PID control to compute servo angle adjustment
4. Updates servo position smoothly

---

## 🎯 How It Works

```
Webcam Frame (640x480)
    ↓
MediaPipe Pose Detection
    ↓
Calculate Torso Center X
    ↓
Send to ESP32: {x: 340, w: 640}
    ↓
ESP32 PID Control
    ↓
Servo Moves Camera
    ↓
Person Centered in Frame
```

---

## 🔧 Configuration

### PID Tuning (in `tracking.cpp`)

If tracking is too slow:
- Increase `Kp` (e.g., 0.10 to 0.12)
- Increase output scaling (e.g., 0.15 to 0.20)

If tracking oscillates:
- Decrease `Kp` (e.g., 0.08 to 0.06)
- Increase `Kd` (e.g., 0.05 to 0.08)
- Increase deadband percentage (e.g., 5% to 7%)

### Deadband Adjustment

Current: `deadband = width * 0.05` (5% of frame)

To make tracking more sensitive:
```cpp
float deadband = width * 0.03; // 3% of frame
```

To make tracking less sensitive (reduce jitter):
```cpp
float deadband = width * 0.08; // 8% of frame
```

---

## 🧪 Testing

### Step 1: Test Servo Hardware
1. Upload your servo test code to ESP32
2. Verify servo moves: 0° → 90° → 180° → 90°
3. If working, proceed to Step 2

### Step 2: Test Tracking Integration
1. Start Python server: `python server.py`
2. Start ESP32 (already running)
3. Open web UI: `http://192.168.137.50`
4. Start an exercise session
5. **Observe**:
   - Camera view shows yellow center line
   - Cyan circle shows your position
   - Servo should move to keep you centered

### Step 3: Verify Tracking Behavior
- **Stand still**: Servo should center you and stop
- **Move left**: Servo should turn left (toward you)
- **Move right**: Servo should turn right (toward you)
- **Move out of frame**: Servo stops (no tracking data)

---

## 🐛 Troubleshooting

### Servo Not Moving
1. Check wiring: Servo signal → Pin 5, Power → 5V, GND → GND
2. Check Serial Monitor for "✓ Servo Initialized at 90 deg"
3. Verify tracking data in network.cpp: `updateTracking(tx, tw)` is called
4. Add debug output in `updateTracking()` (uncomment Serial.printf line)

### Tracking Too Slow
- Increase `Kp` in `tracking.cpp`
- Increase output scaling (0.15 → 0.25)

### Tracking Oscillates (Shakes)
- Decrease `Kp` in `tracking.cpp`
- Increase `Kd` (adds damping)
- Increase deadband percentage

### Person Not Detected
- Ensure good lighting
- Stand 3-6 feet from camera
- Ensure full body is visible
- Check MediaPipe landmarks are detected (should see pose skeleton)

### Servo Moves Wrong Direction
- Check servo wiring (signal wire on Pin 5)
- Verify servo type (standard 180° servo)
- Check servo calibration: `myServo.attach(SERVO_PIN, 500, 2400)`

---

## 📊 Expected Performance

- **Tracking Update Rate**: ~5 Hz (every 200ms)
- **Servo Response Time**: ~1-2 seconds to center person
- **Deadband**: ±32 pixels (5% of 640px frame)
- **Tracking Range**: 0-180 degrees (full servo range)

---

## 🎨 Visual Indicators

### In Camera View:
- **Yellow vertical line**: Frame center (target)
- **Cyan circle**: Your torso center position
- **Cyan horizontal line**: Error distance from center
- **"TRACKING" text**: Active tracking
- **"NO PERSON" text**: No person detected

### On ESP32:
- Servo physically moves camera
- Serial Monitor shows initialization message
- (Optional) Debug output shows tracking calculations

---

## 🔄 Integration with Existing System

The tracking system is **fully integrated** with your existing exercise tracking:

1. **During Exercise**: Tracks person while counting reps
2. **During Rest**: Continues tracking (servo stays active)
3. **When Paused**: Tracking continues (camera follows you)
4. **When No Person**: Tracking stops (servo holds last position)

---

## 📝 Code Changes Summary

### Files Modified:
1. `05_posture_validator_ai.py`
   - Added `calculate_torso_center()` function
   - Added tracking data to payload
   - Added visual tracking indicators

2. `esp32_full_system/ext/tracking.cpp`
   - Improved PID control logic
   - Added adaptive deadband
   - Added anti-windup protection
   - Cleaned up code comments

### Files Unchanged:
- `network.cpp` - Already had tracking handler (no changes needed)
- `esp32_full_system.ino` - Already initializes tracking (no changes needed)

---

## ✅ Next Steps

1. **Test the integration** following the testing steps above
2. **Tune PID values** if needed for your setup
3. **Adjust deadband** if tracking is too sensitive/insensitive
4. **Optional**: Add tilt servo for vertical tracking (future enhancement)

---

## 🎓 Understanding the Math

### Error Calculation:
```
error = (frame_width / 2) - person_x_position
```
- **Positive error**: Person is left of center → Turn servo left
- **Negative error**: Person is right of center → Turn servo right
- **Zero error**: Person is centered → Don't move

### PID Output:
```
output = (Kp × error) + (Ki × integral) + (Kd × derivative)
angle = angle + (output × 0.15)
```

### Servo Mapping:
- **0°**: Camera points right
- **90°**: Camera points center (forward)
- **180°**: Camera points left

---

**Ready to test!** 🚀
