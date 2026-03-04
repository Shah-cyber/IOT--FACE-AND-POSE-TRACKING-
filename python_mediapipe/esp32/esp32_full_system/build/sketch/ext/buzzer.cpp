#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\ext\\buzzer.cpp"
#include <Arduino.h>
#include "../header/buzzer.h"
#include "../header/config.h"

// Initialize passive buzzer with PWM (ESP32 Core 3.x compatible)
void initBuzzer() {
  // New ESP32 Core 3.x API: ledcAttach(pin, freq, resolution)
  ledcAttach(BUZZER_PIN, BUZZER_FREQUENCY, 8); // 8-bit resolution
  ledcWrite(BUZZER_PIN, 0); // Ensure buzzer is off initially
  Serial.println("[Buzzer] Passive Buzzer (KY-006) Initialized on GPIO " + String(BUZZER_PIN));
}

// Turn buzzer on at default frequency
void buzzerOn() {
  ledcWriteTone(BUZZER_PIN, BUZZER_FREQUENCY);
  ledcWrite(BUZZER_PIN, BUZZER_VOLUME); // Duty cycle = volume
}

// Turn buzzer off
void buzzerOff() {
  ledcWriteTone(BUZZER_PIN, 0);
  ledcWrite(BUZZER_PIN, 0);
}

// Beep at default frequency for specified duration
void buzzerBeep(unsigned int duration_ms) {
  buzzerOn();
  delay(duration_ms);
  buzzerOff();
}

// Play a tone at specific frequency for specified duration
void buzzerTone(unsigned int frequency, unsigned int duration_ms) {
  ledcWriteTone(BUZZER_PIN, frequency);
  ledcWrite(BUZZER_PIN, BUZZER_VOLUME); // Duty cycle = volume
  delay(duration_ms);
  ledcWriteTone(BUZZER_PIN, 0);
  ledcWrite(BUZZER_PIN, 0);
}

// Beep with custom frequency
void buzzerBeepTone(unsigned int frequency, unsigned int duration_ms) {
  buzzerTone(frequency, duration_ms);
}
