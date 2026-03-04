# ESP32 Arduino Libraries Required

## Installation Steps

### 1. ESP32 Board Support

**Arduino IDE → File → Preferences**

Add to "Additional Board Manager URLs":
```
https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
```

**Tools → Board → Boards Manager**
- Search: "esp32"
- Install: "esp32 by Espressif Systems" (latest version)

### 2. Required Libraries

**Tools → Manage Libraries**

Install these libraries:

| Library Name | Version | Purpose |
|--------------|---------|---------|
| **LiquidCrystal I2C** | by Frank de Brabander | LCD 16x2 i2c display |
| **DFRobotDFPlayerMini** | by DFRobot | DFPlayer Mini audio |

**Search and install:**

1. Search: "LiquidCrystal I2C"
   - Click "LiquidCrystal I2C by Frank de Brabander"
   - Install latest version

2. Search: "DFPlayerMini"
   - Click "DFRobotDFPlayerMini"
   - Install latest version

### 3. Built-in Libraries (Already Included)

These come with ESP32 board support:
- WiFi
- WebServer
- Wire (for I2C)
- HardwareSerial

---

## Board Settings

**Tools Menu Configuration:**

```
Board: "ESP32 Dev Module"
Upload Speed: "115200"
CPU Frequency: "240MHz (WiFi/BT)"
Flash Frequency: "80MHz"
Flash Mode: "QIO"
Flash Size: "4MB (32Mb)"
Partition Scheme: "Default 4MB with spiffs"
Core Debug Level: "None"
PSRAM: "Disabled"
Port: [Select your COM port]
```

---

## Verification

After installing, restart Arduino IDE and verify:

**Sketch → Include Library →** Should see:
- LiquidCrystal I2C
- DFRobotDFPlayerMini

**Tools → Board →** Should see:
- ESP32 Arduino → ESP32 Dev Module

---

## Troubleshooting Library Issues

**If LiquidCrystal I2C not found:**
- Try alternative: "LiquidCrystal_I2C" by Marco Schwartz
- Both work the same way

**If DFPlayer errors:**
- Make sure using "DFRobotDFPlayerMini" not "DFPlayer_Mini_Mp3"
- Check Serial2 is defined (built-in for ESP32)

**If compilation errors:**
- Update ESP32 board support to latest version
- Restart Arduino IDE
- Try File → Examples → ESP32 → WiFi → WiFiScan to test basic ESP32 setup

---

## Quick Install Script

For Arduino IDE 2.x with Library Manager:

1. Open Library Manager (Ctrl+Shift+I)
2. Install:
   - `LiquidCrystal I2C`
   - `DFRobotDFPlayerMini`
3. Done!
