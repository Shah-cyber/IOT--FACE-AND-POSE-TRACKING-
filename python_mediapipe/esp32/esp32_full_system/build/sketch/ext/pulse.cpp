#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\ext\\pulse.cpp"
#include "../header/pulse.h"
#include "../header/config.h"
#include "../header/state.h"

PulseOximeter pox;

#define REPORTING_PERIOD_MS 1000
uint32_t lastReport = 0;
bool pulseSensorInitialized = false; // Track if sensor was successfully initialized

// Callback (registered below) fired when a pulse is detected
void onBeatDetected() {
    Serial.println("💓 Beat detected!");
}

void initPulse() {
  Serial.println("\n\n=== GY-MAX30100 Pulse Sensor Init ===");

  // NOTE: Wire.begin() is called in display.cpp first
  // Setting I2C clock to 400kHz for better MAX30100 performance
  Wire.setClock(400000);

  // 2) Init MAX30100
  Serial.println("Attempting to initialize MAX30100...");

  // Initialize the PulseOximeter instance
  if (!pox.begin()) {
    Serial.println("❌ FAILED: MAX30100 not found / init failed.");
    Serial.println("   Tips:");
    Serial.println("   - Check I2C wiring: SDA=GPIO21, SCL=GPIO22");
    Serial.println("   - Verify power: 3.3V and GND connected");
    Serial.println("   - Check I2C address: Should be 0x57");
    Serial.println("   - Ensure MAX30100 library is installed");
    Serial.println("   - System will continue without pulse sensor");
    pulseSensorInitialized = false;
    // We do NOT infinite loop here so other systems can still work
  } else {
    Serial.println("✅ SUCCESS: MAX30100 initialized!");
    pulseSensorInitialized = true;

    // Configure sensor for MAXIMUM sensitivity
    // Use highest LED current (50mA) for best signal
    pox.setIRLedCurrent(MAX30100_LED_CURR_50MA);  // Maximum IR LED current
    Serial.println("   ✓ IR LED current: 50mA (MAXIMUM)");
    
    // Note: Red LED current is typically handled automatically by the library
    // for SpO2 calculations. The library manages both IR and Red LEDs internally.
    Serial.println("   ✓ Sensor configured for maximum sensitivity");

    // Register a callback for the beat detection
    pox.setOnBeatDetectedCallback(onBeatDetected);
    Serial.println("   Beat detection callback registered");
    Serial.println("   ⚠️ IMPORTANT: Place finger FIRMLY on sensor");
    Serial.println("   ⚠️ Wait 10-30 seconds for first reading");
    Serial.println("   ⚠️ Keep finger still and maintain good contact");
  }
}

void updatePulse() {
  // Check if sensor was initialized
  if (!pulseSensorInitialized) {
    return; // Don't try to update if sensor failed to initialize
  }
  
  // CRITICAL FIX: Call pox.update() MULTIPLE times per call
  // The MAX30100 needs very frequent polling (every ~10ms) to detect pulses
  // Since the main loop can be blocked by HTTP requests, we poll multiple times here
  for (int i = 0; i < 10; i++) {
    pox.update();
    delayMicroseconds(500);  // Small delay between polls (0.5ms)
  }

  if (millis() - lastReport >= REPORTING_PERIOD_MS) {
    lastReport = millis();

    float bpm = pox.getHeartRate();
    float spO2 = pox.getSpO2();

    // Check for invalid/NaN values
    bool bpmValid = !isnan(bpm) && !isinf(bpm) && bpm > 0 && bpm < 250;
    bool spO2Valid = !isnan(spO2) && !isinf(spO2) && spO2 > 0 && spO2 <= 100;

    // Static counters for invalid readings (must be at function level)
    static int consecutiveInvalidBPM = 0;
    static int consecutiveInvalidSpO2 = 0;

    // Update global variables in state
    if (bpmValid) {
      heartRate = (int)bpm;
      consecutiveInvalidBPM = 0;  // Reset counter on valid reading
    } else {
      consecutiveInvalidBPM++;
      if (consecutiveInvalidBPM > 3) {  // After 3 seconds of invalid readings
        heartRate = 0;
      }
    }
    
    if (spO2Valid) {
      spo2 = (int)spO2;
      consecutiveInvalidSpO2 = 0;  // Reset counter on valid reading
    } else {
      consecutiveInvalidSpO2++;
      if (consecutiveInvalidSpO2 > 3) {  // After 3 seconds of invalid readings
        spo2 = 0;
      }
    }

    // Enhanced debug output with status (log every time to help diagnose)
    Serial.print("[Pulse] Raw: BPM=");
    Serial.print(bpm, 1);
    Serial.print(" SpO2=");
    Serial.print(spO2, 1);
    Serial.print("% | Valid: BPM=");
    Serial.print(bpmValid ? "YES" : "NO");
    Serial.print(" SpO2=");
    Serial.print(spO2Valid ? "YES" : "NO");
    Serial.print(" | Stored: HR=");
    Serial.print(heartRate);
    Serial.print(" SpO2=");
    Serial.print(spo2);
    
    // Add helpful status message with troubleshooting tips
    static unsigned long lastTipTime = 0;
    if (!bpmValid && !spO2Valid) {
      Serial.print(" | ⚠️ No finger detected or poor contact");
      // Show tips every 10 seconds
      if (millis() - lastTipTime > 10000) {
        Serial.println();
        Serial.println("   💡 TIPS: Place finger FIRMLY on sensor, keep STILL, wait 10-30 seconds");
        Serial.println("   💡 Check: Finger covering both red and IR LEDs, no gaps");
        lastTipTime = millis();
      }
    } else if (bpmValid && !spO2Valid) {
      Serial.print(" | ⚠️ HR OK, SpO2 needs better contact");
    } else if (!bpmValid && spO2Valid) {
      Serial.print(" | ⚠️ SpO2 OK, HR needs better contact");
    } else {
      Serial.print(" | ✅ Both readings valid");
      lastTipTime = 0;  // Reset tip timer on success
    }
    Serial.println();
  }
}
