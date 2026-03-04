#include <Arduino.h>
#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\esp32_full_system.ino"
/*
 * ESP32 Smart Posture System - Modularized
 */

#include <HTTPClient.h>
#include "header/config.h"
#include "header/state.h"
#include "header/led.h"
#include "header/display.h"
// #include "header/buzzer.h" // [NEW] Passive Buzzer (KY-006)
#include "header/network.h"
#include "header/pulse.h" // [NEW] MAX30100 Pulse Sensor
#include "header/input.h" // [NEW]
#include "header/tracking.h" // [NEW] Servo Tracking
#include "soc/soc.h"  // [NEW] Brownout fix
#include "soc/rtc_cntl_reg.h" // [NEW] Brownout fix

// In a typical Arduino IDE setup, files in 'ext' are not automatically compiled.
// To ensure this compiles correctly without changing the IDE configuration,
// we include the implementation files here.
#include "ext/state.cpp"
#include "ext/led.cpp"
#include "ext/display.cpp"
// #include "ext/buzzer.cpp" // [NEW] Passive Buzzer
#include "ext/network.cpp"
#include "ext/pulse.cpp" // [NEW]
#include "ext/input.cpp" // [NEW]
#include "ext/tracking.cpp" // [NEW]

// #include <ESP32Servo.h>

// #define SERVO_PIN 13

// Servo myServo2;

#line 36 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\esp32_full_system.ino"
void setup();
#line 85 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\esp32_full_system.ino"
void loop();
#line 36 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\esp32_full_system.ino"
void setup() {
  WRITE_PERI_REG(RTC_CNTL_BROWN_OUT_REG, 0); // [NEW] Disable brownout detector
  
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("\n\n=================================");
  Serial.println("ESP32 Smart Posture System v1.0");
  Serial.println("=================================\n");
  Serial.println("=================================\n");
  
  initLED(); 
  initDisplay(); // [CRITICAL] Init Display BEFORE tracking (which uses display.print)
  initInput();
  initPulse();

  // [CRITICAL] Initialize Servo FIRST - before anything else that uses PWM
  // This avoids timer conflicts with buzzer
  Serial.println("\n=== SERVO INIT ===");
  initTracking(); // Servo Tracking - Check Serial Monitor for servo test
  delay(500);
  Serial.println("=== SERVO INIT DONE ===\n");
  
  // Test passive buzzer with a simple melody
  // buzzerTone(1000, 200);  // Play 1kHz for 200ms
  // delay(100);
  // buzzerTone(1500, 200);  // Play 1.5kHz for 200ms
  // delay(100);
  // buzzerTone(2000, 300);  // Play 2kHz for 300ms
  
  initWiFi();     // Connects to WiFi
  initServer();   // Starts HTTP server
  initWebSocket(); // Starts WS tracking server (port 81)
  
  // Ready state
  // Ready state
  updateDisplay();
  
  setRGB(255, 0);  // Magenta = ready
  delay(1000);
  delay(1000);
  // Keep LED on or set to default state
}

bool triggered = true;

unsigned long lastDisplayTime = 0;
const unsigned long DISPLAY_INTERVAL = 200; // Update every 200ms

void loop() {
  // 0. Update Sensors
  updatePulse();

  // 1. Maintain Web Server (Critical)
  server.handleClient();
  wsLoop(); // Maintain WebSocket + tracking timeout/target-lock
  
  // 2. Check Hardware Inputs
  checkButton(); 
  // updateVolume(); // Optional: Uncomment if volume pot is used, but checkButton is main input 
  
  // 3. Timed Display Update
  if (millis() - lastDisplayTime > DISPLAY_INTERVAL) {
    updateDisplay();
    lastDisplayTime = millis();
  }

  // [NEW] Auto-reset to READY after session completion (increased delay to 10 seconds)
  // This gives user time to see the success message on OLED
  if (sessionDone && sessionDoneAtMs > 0 && (millis() - sessionDoneAtMs) > 10000) {
    Serial.println("[Main] Auto-resetting to READY state after completion");
    // Reset local ESP32 UI state (Python process is already stopped by web UI)
    repCount = 0;
    currentExercise = "READY";
    currentFeedback = "Waiting...";
    postureGood = false;
    isPaused = false;
    inRestMode = false;
    restTimeRemaining = 0;
    sessionDone = false;
    sessionDoneAtMs = 0;
    currentSet = 0;
    totalSets = 0;
    shouldNextSet = false;
    shouldResetClient = false;

    setRGB(255, 0); // back to ready color
    updateDisplay();
    Serial.println("[Main] Reset complete - system ready for next session");
  }
  
  // Only trigger start if connected, triggered (first run), and NOT paused
  if(WiFi.status() == WL_CONNECTED && triggered && !isPaused){
    HTTPClient http;
    String url = "http://" + String(server_ip) + ":" + String(server_port) + "/start";
    http.begin(url);
    int httpResponseCode = http.GET();
    http.end();
    triggered = false;
  }
}


