#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\ext\\led.cpp"
#include <Arduino.h>
#include "../header/led.h"
#include "../header/config.h"
#include "../header/state.h"
// #include "../header/buzzer.h"

void initLED() {
  pinMode(RGB_RED_PIN, OUTPUT);
  pinMode(RGB_GREEN_PIN, OUTPUT);
  setRGB(0, 0);  // Blue = starting up
}

void setRGB(int red, int green) {
  digitalWrite(RGB_RED_PIN, red == 255 ? HIGH : LOW);
  digitalWrite(RGB_GREEN_PIN, green == 255 ? HIGH : LOW);
}

void updateLED() {
  static bool lastPostureState = true;  // Track previous state to detect changes
  static unsigned long lastBeepTime = 0;
  const unsigned long BEEP_INTERVAL = 500;  // Beep every 500ms when bad form
  
  if (postureGood) {
    setRGB(0, 255);  // Green = good posture
    // Turn off buzzer when form is good
    // buzzerOff();
  } else {
    setRGB(255, 0);  // Red = bad posture
    // Beep periodically when form is bad (every 500ms)
    // if (millis() - lastBeepTime >= BEEP_INTERVAL) {
    //   buzzerBeep(200);  // Beep for 200ms
    //   lastBeepTime = millis();
    // }
  }
  
  lastPostureState = postureGood;
}
