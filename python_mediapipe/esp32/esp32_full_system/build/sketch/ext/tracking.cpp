#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\ext\\tracking.cpp"
#include "../header/tracking.h"
#include "../header/config.h"
#include "../header/display.h"
#include <ESP32Servo.h>

Servo myServo;

// Tracking State (No-PID: Direct mapping + Smoothing)
float currentAngle = 90.0; // Current servo angle (degrees)
bool servoInitialized = false; // Track if servo was successfully initialized

void initTracking() {
  Serial.println("[Tracking] Initializing Servo...");
  Serial.printf("[Tracking] Using SERVO_PIN: %d\n", SERVO_PIN);
  
  // ESP32Servo specific settings
  myServo.setPeriodHertz(50); 
  myServo.attach(SERVO_PIN, 500, 2400); // Standard min/max for SG90/MG90S
  
  delay(100);
  Serial.println("✓ Servo attached successfully");
  servoInitialized = true;
  
  Serial.printf("✓ Servo Initialized at %.1f deg (PIN %d)\n", currentAngle, SERVO_PIN);

  // Test sequence
  setServoAngle(0);
  delay(1000);
  setServoAngle(180);
  delay(1000);
  setServoAngle(90);
  delay(1000);
  
  Serial.println("✓ Servo test complete");
}

void setServoAngle(int angle) {
  if (!servoInitialized) return;
  
  // Constrain angle
  angle = constrain(angle, 0, 180);
  
  myServo.write(angle);
  currentAngle = angle;
}

void updateTracking(int x, int width) {
  // Check if servo was initialized
  if (!servoInitialized) {
    Serial.println("⚠️ [Tracking] Servo NOT initialized!");
    return;
  }
  
  // Validate input data
  if (width <= 0 || x < 0) {
    return;
  }
  
  // Proportional Control for Smooth Tracking
  int centerX = width / 2;
  int error = x - centerX; // Negative if target is to the left, Positive if to the right
  
  // Deadzone to prevent jitter (e.g. 40 pixels)
  if (abs(error) < 40) {
    return;
  }
  
  // Proportional Gain (Kp) - Small value for smooth movement
  // Adjust this value: higher = faster/more jitter, lower = smoother/slower
  float Kp = 0.03; 
  
  // Calculate change in angle
  // X increases to the right. 
  // If x is large (right), error is positive.
  // We want angle to INCREASE (150 is right).
  // So we ADD the change.
  float change = error * Kp;
  
  // Update current angle
  currentAngle += change;
  
  // Constrain to safe servo range
  currentAngle = constrain(currentAngle, 30.0f, 150.0f);
  
  // Write to servo
  setServoAngle((int)currentAngle);
  
  // Log occasionally to avoid flooding
  static unsigned long lastLog = 0;
  if(millis() - lastLog > 200){
     Serial.printf("[Tracking] err=%d change=%.2f angle=%.1f\n", error, change, currentAngle);
     lastLog = millis();
  }
}

// [NEW] Return servo to center position (90° = camera straight forward)
void returnToCenter() {
  if (!servoInitialized) return;
  
  // Always move to center
  if (abs(currentAngle - 90.0f) > 0.5f) {
    Serial.println("[Tracking] Returning to center position (90°)...");
    currentAngle = 90.0f; // Update float state
    setServoAngle(90);
  }
}
