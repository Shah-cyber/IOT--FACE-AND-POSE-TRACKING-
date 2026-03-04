# Servo Tracking Debug Guide

## 🔍 Problem: Yellow Line Appears But Servo Doesn't Move

The yellow tracking line appears (Python is detecting person), but the servo isn't moving.

---

## ✅ Changes Made

### 1. **Added Debug Output**
- **Python**: Prints tracking data being sent (`x`, `w`, `error`)
- **ESP32**: Prints received data and tracking calculations

### 2. **Fixed Validation**
- Changed `x <= 0` check to allow `x = 0` (person at left edge)
- Now only rejects if `x < 0` or `x > width`

### 3. **Improved Sensitivity**
- **Deadband**: Reduced from 5% to 3% of frame width
- **Output threshold**: Reduced from 0.5 to 0.1 (more sensitive)

---

## 🧪 Debugging Steps

### Step 1: Check Python Console
When you run `05_posture_validator_ai.py`, you should see:
```
[Tracking] Sending: x=340, w=640, error=-20
[Tracking] Sending: x=350, w=640, error=-30
```

**If you see this**: Python is sending data ✅  
**If you DON'T see this**: Python isn't detecting person or calculating position

### Step 2: Check ESP32 Serial Monitor
Open Serial Monitor (115200 baud) and look for:
```
[Network] Received tracking: x=340, w=640
[Tracking] x=340, w=640, error=-20.0, output=-1.60, angle=89.8
```

**If you see this**: ESP32 is receiving and processing data ✅  
**If you see "No tracking data"**: Data not reaching ESP32 ❌

### Step 3: Check for Error Messages
Look for these in Serial Monitor:
- `[Tracking] Invalid width rejected` → Width is 0 or negative
- `[Tracking] Invalid x position rejected` → X out of bounds
- `[Tracking] In deadband` → Person too close to center (within 3%)
- `[Tracking] Output too small` → Calculated movement too small

---

## 🔧 Common Issues & Fixes

### Issue 1: "No tracking data (x or w missing)"
**Cause**: Python not sending `x` and `w` in payload  
**Fix**: Check Python console - if you see "No person detected", MediaPipe isn't detecting pose

### Issue 2: "Invalid data rejected"
**Cause**: Invalid `x` or `w` values  
**Fix**: Check Python console to see what values are being sent

### Issue 3: "In deadband"
**Cause**: Person is within 3% of center (19 pixels for 640px width)  
**Fix**: This is normal - servo won't move if you're already centered

### Issue 4: "Output too small"
**Cause**: Calculated movement is less than 0.1 degrees  
**Fix**: Move further from center, or increase `Kp` in `tracking.cpp`

### Issue 5: Servo Not Initialized
**Check**: Look for this in Serial Monitor at startup:
```
[Tracking] Initializing Servo...
✓ Servo Initialized at 90 deg
```
**If missing**: Servo initialization failed - check wiring

---

## 🎯 Quick Test

1. **Upload updated ESP32 code** (with debug output)
2. **Run Python script** with debug output
3. **Open Serial Monitor** (115200 baud)
4. **Start exercise session**
5. **Move left/right** and watch Serial Monitor

**Expected Output:**
```
[Network] Received tracking: x=200, w=640
[Tracking] x=200, w=640, error=120.0, output=9.60, angle=91.4
[Network] Received tracking: x=250, w=640
[Tracking] x=250, w=640, error=70.0, output=5.60, angle=92.0
```

---

## 🔧 Manual Servo Test

If servo still doesn't move, test it directly:

1. **Upload your servo test code** (the one you showed me)
2. **Verify servo moves**: 0° → 90° → 180° → 90°
3. **If servo moves**: Hardware is OK ✅
4. **If servo doesn't move**: Check wiring (Pin 5, 5V, GND)

---

## 📊 Understanding the Output

### Example Output:
```
[Tracking] x=200, w=640, error=120.0, output=9.60, angle=91.4
```

- **x=200**: Person is at pixel 200 (left side of 640px frame)
- **w=640**: Frame width is 640 pixels
- **error=120.0**: Person is 120 pixels left of center (320 - 200 = 120)
- **output=9.60**: PID calculated 9.6 degrees adjustment
- **angle=91.4**: Servo will move to 91.4 degrees (slightly left of center)

### What Should Happen:
- **error > 0**: Person left of center → Servo turns left (angle increases)
- **error < 0**: Person right of center → Servo turns right (angle decreases)
- **error ≈ 0**: Person centered → Servo doesn't move (in deadband)

---

## 🎛️ Tuning Parameters

If tracking is too slow, increase `Kp` in `tracking.cpp`:
```cpp
float Kp = 0.12;  // Increased from 0.08
```

If tracking oscillates, decrease `Kp`:
```cpp
float Kp = 0.06;  // Decreased from 0.08
```

---

## ✅ Next Steps

1. **Upload the updated ESP32 code**
2. **Run Python script** and watch console
3. **Open Serial Monitor** and watch for debug messages
4. **Share the Serial Monitor output** if servo still doesn't move

The debug output will tell us exactly where the problem is! 🔍
