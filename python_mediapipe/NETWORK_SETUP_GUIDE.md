# 📡 Network Setup Guide: Laptop Hotspot → ESP32

## 🎯 Goal

Connect laptop and ESP32 to the same network using your laptop's WiFi hotspot so Python can send data to ESP32.

---

## 📶 Network Architecture

```
Phone (Mobile Hotspot)
    ↓ (WiFi)
Your Laptop
    ├─ Internet from phone
    ├─ Python posture detection
    └─ Creates WiFi Hotspot
        ↓ (WiFi)
     ESP32
        ├─ Receives commands
        ├─ RGB LED feedback
        ├─ LCD display
        └─ DFPlayer audio
```

---

## 🔧 Step-by-Step Setup

### **Step 1: Connect Laptop to Phone Hotspot**

1. **On your phone:**
   - Enable Mobile Hotspot
   - Note the hotspot name and password
   
2. **On your laptop:**
   - Connect to your phone's WiFi hotspot
   - Verify internet connection works

---

### **Step 2: Create Laptop WiFi Hotspot**

#### **For Windows 10/11:**

**Method 1: Settings (Recommended)**

1. Open **Settings** → **Network & Internet** → **Mobile hotspot**

2. Configure:
   - **Share my Internet connection from:** WiFi (your phone's hotspot)
   - **Share over:** WiFi
   - **Network name:** Choose a name (e.g., "Laptop_Hotspot")
    - **Network password:** Choose a password (min 8 characters)

3. **Turn on** Mobile hotspot

4. **Note the Network name and Password** - you'll need these for ESP32!

**Method 2: Command Line**

```cmd
# Enable hotspot
netsh wlan set hostednetwork mode=allow ssid=Laptop_Hotspot key=YourPassword123

# Start hotspot
netsh wlan start hostednetwork

# Check status
netsh wlan show hostednetwork
```

---

### **Step 3: Find Your Laptop's IP on Hotspot Network**

**Open Command Prompt and run:**

```cmd
ipconfig
```

**Look for** `Wireless LAN adapter Local Area Connection* X` or `Microsoft Wi-Fi Direct Virtual Adapter`

```
Wireless LAN adapter Local Area Connection* 10:
   IPv4 Address. . . . . . . . . : 192.168.137.1
   Subnet Mask . . . . . . . . . : 255.255.255.0
```

**Your laptop IP is usually:** `192.168.137.1` (this is the gateway for hotspot clients)

---

### **Step 4: Configure ESP32 Code**

1. **Open** `esp32_full_system.ino` in Arduino IDE

2. **Find these lines** (near the top):

```cpp
const char* ssid = "YOUR_LAPTOP_HOTSPOT_NAME";     // Change this!
const char* password = "YOUR_HOTSPOT_PASSWORD";    // Change this!
```

3. **Replace with your hotspot details:**

```cpp
const char* ssid = "Laptop_Hotspot";           // Your laptop hotspot name
const char* password = "YourPassword123";       // Your hotspot password
```

4. **Save the file!**

---

### **Step 5: Upload Code to ESP32**

1. **Connect ESP32 to laptop** via USB cable

2. **In Arduino IDE:**
   - Tools → Board → ESP32 Arduino → ESP32 Dev Module
   - Tools → Port → Select your ESP32's COM port (e.g., COM3, COM5)
   - Tools → Upload Speed → 115200

3. **Click Upload** button (→)

4. **Wait** for "Done uploading" message

---

### **Step 6: Find ESP32's IP Address**

1. **Open Serial Monitor:**
   - Tools → Serial Monitor
   - Set baud rate to **115200**

2. **Press ESP32 RESET button** (on the board)

3. **Look for output:**

```
=================================
ESP32 Smart Posture System v1.0
=================================

[1/4] Initializing LCD...
[2/4] Initializing DFPlayer...
✓ DFPlayer Mini Ready!
[3/4] Connecting to WiFi...
.....
✓ WiFi Connected!
IP Address: 192.168.137.100    ← THIS IS YOUR ESP32 IP!
[4/4] Setting up HTTP server...
✓ HTTP Server Started!

=================================
READY! Send commands to:
http://192.168.137.100          ← COPY THIS!
=================================
```

4. **Copy the IP address!** (e.g., `192.168.137.100`)

---

### **Step 7: Update Python Script**

1. **Open** `06_esp32_integration.py`

2. **Find this line** (near the top):

```python
ESP32_IP = "192.168.137.100"  # CHANGE THIS!
```

3. **Replace with your ESP32's actual IP:**

```python
ESP32_IP = "192.168.137.152"  # Use IP from Serial Monitor
```

4. **Save the file!**

---

### **Step 8: Test the Connection**

#### **Test 1: Browser Test**

1. **On your laptop**, open web browser

2. **Go to:** `http://192.168.137.100` (use your ESP32's IP)

3. **You should see:** ESP32 Posture Monitor web page!

#### **Test 2: Python Test**

1. **Activate Python environment:**

```cmd
cd "c:\Users\User\OneDrive\Documents\flutter projects\Project iot\python_mediapipe"
venv_312\Scripts\activate
```

2. **Install requests library** (if not installed):

```cmd
pip install requests
```

3. **Run the integration script:**

```cmd
python 06_esp32_integration.py
```

4. **Watch for:**
```
ESP32 Target: http://192.168.137.100:80
Testing connection...
✓ ESP32 Connected!
```

5. **Do bicep curls** and watch:
   - Python screen: Rep counter
   - ESP32 LCD: Shows reps and feedback
   - RGB LED: Green (good) / Red (bad)
   - Speaker: Audio feedback

---

## 🎛️ ESP32 LCD Configuration

If LCD doesn't work, try changing the I2C address:

**In Arduino code, change:**

```cpp
LiquidCrystal_I2C lcd(0x27, 16, 2);  // Try 0x27 first
```

**If no display, try:**

```cpp
LiquidCrystal_I2C lcd(0x3F, 16, 2);  // Alternative address
```

---

## 🔊 DFPlayer Mini SD Card Setup

### **1. Format SD Card**

- **File System:** FAT32
- **Size:** ≤32GB
- **Allocation unit size:** Default or 4096 bytes

### **2. Create Folder**

Create a folder named: **`mp3`** (lowercase!)

### **3. Audio Files**

Download or record these messages and save as MP3:

| Filename | Message | When Used |
|----------|---------|-----------|
| `0001.mp3` | "Good form!" | Correct posture |
| `0002.mp3` | "Keep shoulder stable!" | Shoulder swinging |
| `0003.mp3` | "Straighten your back!" | Bad squat form |
| `0004.mp3` | "Go deeper!" | Shallow squat |
| `0005.mp3` | "Great rep!" | Completed rep |

**Text-to-Speech Tools:**
- https://ttsmaker.com/ (free, high quality)
- https://www.naturalreaders.com/online/

**Save format:**
- Bitrate: 128 kbps
- Sample rate: 44.1 kHz or 48 kHz
- Mono or Stereo

### **4. File Structure**

```
SD Card (FAT32)
└── mp3/
    ├── 0001.mp3
    ├── 0002.mp3
    ├── 0003.mp3
    ├── 0004.mp3
    └── 0005.mp3
```

---

## 🔌 RGB LED Notes (Common Cathode)

Your 4-pin RGB LED has:
- **R (Red) Pin**
- **G (Green) Pin**
- **B (Blue) Pin**
- **Common Cathode (-)** → Connect to GND

**Note:** You mentioned no resistors yet. For **testing**, you can connect directly, but:
- ⚠️ **LEDs may be too bright** (uncomfortable)
- ⚠️ **May reduce LED lifespan**

**Recommended (when you get resistors):**
- Use 220Ω resistor on each color pin (R, G, B)
- Very cheap (~$0.10 each or $1 for 100pcs)

**Without resistors (temporary):**
- Set PWM values lower in code (e.g., 50 instead of 255)

---

## 🐛 Troubleshooting

### **ESP32 won't connect to WiFi**

1. **Check hotspot is ON** on laptop
2. **Verify SSID and password** in code (case-sensitive!)
3. **ESP32 may need restart** after uploading
4. **Check Serial Monitor** for error messages

### **Python can't reach ESP32**

1. **Verify both on same network:**
   - Laptop: Check WiFi settings
   - ESP32: Check Serial Monitor for IP

2. **Ping ESP32 from laptop:**
   ```cmd
   ping 192.168.137.100
   ```
   Should see replies!

3. **Firewall blocking?**
   - Temporarily disable Windows Firewall
   - Or allow Python in Firewall settings

### **LCD shows garbage characters**

- Wrong I2C address! Try `0x3F` instead of `0x27`
- Run I2C connector scan sketch to find address

### **No audio from DFPlayer**

1. **Check SD card format** (FAT32)
2. **Verify folder name** (`mp3` lowercase)
3. **Check file names** (`0001.mp3`, not `1.mp3`)
4. **Check Serial Monitor** for "DFPlayer Ready"
5. **Try different SD card** (some cards don't work)

---

## ✅ Success Checklist

- [ ] Laptop connected to phone hotspot
- [ ] Laptop hotspot enabled and running
- [ ] ESP32 code uploaded successfully
- [ ] ESP32 connects to laptop hotspot (check Serial Monitor)
- [ ] ESP32 IP address noted
- [ ] Python script updated with ESP32 IP
- [ ] Browser can access ESP32 web page
- [ ] Python test connection successful
- [ ] LCD displays "READY"
- [ ] RGB LED lights up
- [ ] DFPlayer plays audio (if SD card ready)
- [ ] Bicep curls update ESP32 display!

---

## 📝 Quick Reference

**Laptop Hotspot IP:** Usually `192.168.137.1`  
**ESP32 IP:** Check Serial Monitor (e.g., `192.168.137.100`)  
**ESP32 Web Interface:** `http://<ESP32_IP>/`  
**ESP32 Status API:** `http://<ESP32_IP>/status`  

**Python Command:**
```cmd
cd "c:\Users\User\OneDrive\Documents\flutter projects\Project iot\python_mediapipe"
venv_312\Scripts\activate
python 06_esp32_integration.py
```

---

**You're all set! 🎉**

When everything is connected, you'll have:
- 💻 Python detecting your posture
- 📱 ESP32 LCD showing reps
- 🚦 RGB LED giving visual feedback  
- 🔊 Speaker giving audio feedback

**Next:** Web dashboard for tracking history!
