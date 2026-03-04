/*
 * MAX30100 Pulse Oximeter Test Sketch
 * Tests heart rate (BPM) and SpO2 sensor
 * 
 * Wiring (ESP32):
 * - VIN/VCC -> 3.3V
 * - GND     -> GND
 * - SDA     -> GPIO 21
 * - SCL     -> GPIO 22
 * 
 * Open Serial Monitor at 115200 baud
 */

#include <Wire.h>
#include "MAX30100_PulseOximeter.h"

// Reporting interval (ms)
#define REPORTING_PERIOD_MS 1000

PulseOximeter pox;
uint32_t lastReportTime = 0;

// Callback fired when a heartbeat is detected
void onBeatDetected() {
    Serial.println("💓 BEAT!");
}

void setup() {
    Serial.begin(115200);
    delay(1000);
    
    Serial.println("\n\n========================================");
    Serial.println("    MAX30100 PULSE SENSOR TEST");
    Serial.println("========================================\n");
    
    // I2C Scanner first
    Serial.println(">>> Step 1: Scanning I2C bus...");
    Wire.begin(21, 22);  // SDA=21, SCL=22
    
    int deviceCount = 0;
    for (byte addr = 1; addr < 127; addr++) {
        Wire.beginTransmission(addr);
        if (Wire.endTransmission() == 0) {
            Serial.print("   Found device at 0x");
            if (addr < 16) Serial.print("0");
            Serial.print(addr, HEX);
            
            if (addr == 0x57) Serial.print(" <- MAX30100/MAX30102");
            Serial.println();
            deviceCount++;
        }
    }
    
    if (deviceCount == 0) {
        Serial.println("   ❌ NO I2C DEVICES FOUND!");
        Serial.println("   Check wiring: SDA->21, SCL->22, VCC->3.3V, GND->GND");
        while(1) delay(1000);  // Stop here
    }
    Serial.println("   ✅ I2C Scan complete\n");
    
    // Initialize MAX30100
    Serial.println(">>> Step 2: Initializing MAX30100...");
    
    // Set I2C to 400kHz for better performance
    Wire.setClock(400000);
    
    if (!pox.begin()) {
        Serial.println("   ❌ FAILED to initialize MAX30100!");
        Serial.println("\n   TROUBLESHOOTING:");
        Serial.println("   1. Check I2C wiring (SDA=21, SCL=22)");
        Serial.println("   2. Ensure 3.3V power (NOT 5V on some modules)");
        Serial.println("   3. Try adding 4.7k pull-up resistors on SDA/SCL");
        Serial.println("   4. Cheap modules may have bad IR LEDs");
        while(1) delay(1000);  // Stop here
    }
    
    Serial.println("   ✅ MAX30100 Initialized!\n");
    
    // Configure for maximum sensitivity
    Serial.println(">>> Step 3: Configuring sensor...");
    pox.setIRLedCurrent(MAX30100_LED_CURR_50MA);  // Maximum LED current
    Serial.println("   ✅ IR LED: 50mA (MAXIMUM)");
    
    // Register beat detection callback
    pox.setOnBeatDetectedCallback(onBeatDetected);
    Serial.println("   ✅ Beat detection callback set\n");
    
    Serial.println("========================================");
    Serial.println("   READY! Place finger on sensor");
    Serial.println("========================================");
    Serial.println("\nTIPS:");
    Serial.println("- Press finger FIRMLY on sensor");
    Serial.println("- Cover BOTH LEDs completely");
    Serial.println("- Keep finger STILL");
    Serial.println("- Wait 15-30 seconds for readings\n");
    Serial.println("Reading every 1 second...\n");
}

void loop() {
    // CRITICAL: Must call update() frequently!
    pox.update();
    
    // Report values every second
    if (millis() - lastReportTime > REPORTING_PERIOD_MS) {
        lastReportTime = millis();
        
        float bpm = pox.getHeartRate();
        float spo2 = pox.getSpO2();
        
        // Check if values are valid
        bool bpmValid = !isnan(bpm) && !isinf(bpm) && bpm > 30 && bpm < 220;
        bool spo2Valid = !isnan(spo2) && !isinf(spo2) && spo2 > 50 && spo2 <= 100;
        
        Serial.print("[");
        Serial.print(millis() / 1000);
        Serial.print("s] ");
        
        // Heart Rate
        Serial.print("HR: ");
        if (bpmValid) {
            Serial.print((int)bpm);
            Serial.print(" bpm ✅");
        } else {
            Serial.print("-- (no reading)");
        }
        
        Serial.print("  |  ");
        
        // SpO2
        Serial.print("SpO2: ");
        if (spo2Valid) {
            Serial.print((int)spo2);
            Serial.print("% ✅");
        } else {
            Serial.print("-- (no reading)");
        }
        
        // Status message
        if (!bpmValid && !spo2Valid) {
            Serial.print("  ⚠️ No finger detected");
        } else if (bpmValid && spo2Valid) {
            Serial.print("  🎉 Both readings OK!");
        }
        
        Serial.println();
    }
}
