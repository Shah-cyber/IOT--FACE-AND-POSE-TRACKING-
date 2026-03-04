# Heart Rate Sensor Functionality Test

## ✅ Code Status: **FULLY INTEGRATED**

The heart rate (pulse oximeter) code is properly integrated into your system. Here's what's implemented:

---

## 📋 Implementation Summary

### 1. **Hardware Integration**
- **Sensor**: MAX30100/MAX30102 Pulse Oximeter
- **Interface**: I2C (SDA=GPIO21, SCL=GPIO22)
- **Address**: 0x57
- **Library**: MAX30100_PulseOximeter

### 2. **Code Flow**
```
ESP32 Startup
    ↓
initPulse() - Initializes sensor
    ↓
Loop (every iteration)
    ↓
updatePulse() - Updates readings every 1 second
    ↓
Stores in: heartRate, spo2 (global variables)
    ↓
Sent to Web UI via /status endpoint
    ↓
Displayed in:
  - Web UI (Active Session page)
  - OLED Display
  - History (after session)
```

### 3. **Data Display Locations**

#### A. **Web UI** (Active Session Page)
- Heart Rate: Large display in red box
- SpO2: Large display in blue box
- Updates every 500ms (polling)

#### B. **OLED Display**
- HR: Top right corner
- SpO2: Below HR
- Updates every 200ms

#### C. **History Page**
- Shows average HR and SpO2 from completed sessions

---

## 🧪 How to Test

### Step 1: Check Serial Monitor at Startup

When ESP32 boots, you should see:

**✅ If sensor is working:**
```
=== I2C Scanner + GY-MAX30100 Test ===
Scanning I2C bus...
Found device at: 0x57 (Likely MAX30100/MAX3010x)
I2C scan complete.

Attempting to initialize MAX30100...
✅ SUCCESS: MAX30100 initialized!
   LED current set to 7.6mA
   Beat detection callback registered
   Place finger on sensor and wait 10-30 seconds for first reading...
```

**❌ If sensor is NOT working:**
```
=== I2C Scanner + GY-MAX30100 Test ===
Scanning I2C bus...
No I2C devices found. Check SDA/SCL/VCC/GND.

Attempting to initialize MAX30100...
❌ FAILED: MAX30100 not found / init failed.
   Tips:
   - Check I2C wiring: SDA=GPIO21, SCL=GPIO22
   - Verify power: 3.3V and GND connected
   - Check I2C address: Should be 0x57
   - Ensure MAX30100 library is installed
   - System will continue without pulse sensor
```

### Step 2: Check Serial Monitor During Operation

Every 1 second, you should see:
```
[Pulse] BPM: 72.5 | SpO2: 98.2 % | Stored: HR=73, SpO2=98
```

**If you see:**
- `BPM: 0.0` or `SpO2: 0.0` → Sensor not reading (finger not placed correctly)
- `BPM: -1.0` or invalid values → Sensor initialization failed
- Valid numbers (60-100 BPM, 95-100% SpO2) → ✅ **Working!**

### Step 3: Test in Web UI

1. **Open Web UI**: `http://192.168.137.50`
2. **Start an exercise session**
3. **Place finger on sensor** (MAX30100)
4. **Wait 10-30 seconds** for first reading
5. **Check Active Session page**:
   - Heart Rate should show numbers (not "--")
   - SpO2 should show percentage (not "--")

### Step 4: Check OLED Display

Look at the OLED screen:
- **Top right**: Should show "HR: 72" (or current BPM)
- **Below HR**: Should show "O2: 98%" (or current SpO2)

---

## 🔧 Troubleshooting

### Issue 1: "No I2C devices found"

**Possible Causes:**
- Wrong wiring (SDA/SCL swapped)
- No power to sensor (3.3V/GND not connected)
- I2C pull-up resistors missing (usually 4.7kΩ)
- Sensor not connected

**Fix:**
1. Check wiring:
   - SDA → GPIO21
   - SCL → GPIO22
   - VCC → 3.3V
   - GND → GND
2. Add pull-up resistors (4.7kΩ) if not on sensor board
3. Verify sensor is powered (LED should glow)

### Issue 2: "MAX30100 not found / init failed"

**Possible Causes:**
- Wrong I2C address
- Sensor not responding
- Library issue

**Fix:**
1. Check I2C scanner output - should see 0x57
2. Try different I2C address if using different sensor
3. Reinstall MAX30100 library

### Issue 3: "BPM: 0.0" or "SpO2: 0.0"

**Possible Causes:**
- Finger not placed correctly
- Finger moving too much
- Sensor needs calibration
- Not enough pressure

**Fix:**
1. **Place finger firmly** on sensor (not too tight, not too loose)
2. **Keep finger still** - movement causes bad readings
3. **Wait 10-30 seconds** - sensor needs time to stabilize
4. **Try different finger** - index finger usually works best
5. **Check LED** - should see red/IR light through finger

### Issue 4: Values showing "--" in Web UI

**Possible Causes:**
- Sensor not initialized (heartRate = 0, spo2 = 0)
- Invalid readings (outside valid range)

**Fix:**
1. Check Serial Monitor for initialization message
2. Verify sensor is working (see Step 1)
3. Place finger on sensor and wait
4. Check if values are being sent: Open browser console, check `/status` response

---

## 📊 Expected Values

### Normal Ranges:
- **Heart Rate**: 60-100 BPM (resting), 100-180 BPM (during exercise)
- **SpO2**: 95-100% (normal), <95% (concerning)

### During Exercise:
- Heart rate should **increase** during workout
- SpO2 should stay **above 95%**

---

## 🔍 Debug Commands

### Check if data is being sent:
1. Open browser console (F12)
2. Go to Network tab
3. Look for `/status` requests
4. Check response JSON - should have `"hr"` and `"spo2"` fields

### Manual API Test:
```bash
curl http://192.168.137.50/status
```

Should return JSON with:
```json
{
  "reps": 5,
  "set": 1,
  "hr": 72,
  "spo2": 98,
  ...
}
```

---

## ✅ Verification Checklist

- [ ] Serial Monitor shows "✅ SUCCESS: MAX30100 initialized!"
- [ ] Serial Monitor shows periodic "[Pulse] BPM: X | SpO2: Y" messages
- [ ] Web UI shows heart rate numbers (not "--")
- [ ] Web UI shows SpO2 percentage (not "--")
- [ ] OLED display shows HR and O2 values
- [ ] Values change when finger is placed/removed
- [ ] Heart rate increases during exercise

---

## 🎯 Quick Test

1. **Upload code** with debug output
2. **Open Serial Monitor** (115200 baud)
3. **Check initialization** message
4. **Place finger** on sensor
5. **Wait 30 seconds**
6. **Check Serial Monitor** for readings
7. **Check Web UI** for displayed values

If all steps show valid data → **✅ Heart rate is functioning!**

---

## 📝 Code Locations

- **Initialization**: `ext/pulse.cpp` → `initPulse()`
- **Update Loop**: `ext/pulse.cpp` → `updatePulse()`
- **Global Variables**: `header/state.h` → `heartRate`, `spo2`
- **Web API**: `ext/network.cpp` → `handleStatus()` (lines 444-445)
- **Web UI Display**: `ext/network.cpp` → HTML/JS (lines 163-170, 366-368)
- **OLED Display**: `ext/display.cpp` → `updateDisplay()` (lines 188-196)

---

**If you're still having issues, check the Serial Monitor output and share it!** 🔍
