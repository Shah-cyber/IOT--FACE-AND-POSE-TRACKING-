#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\ext\\input.cpp"
#include <Arduino.h>
#include "../header/input.h"
#include "../header/config.h"
#include "../header/state.h"
#include "../header/tracking.h"  // [NEW] For returnToCenter()
#include "../header/display.h"
#include "../header/led.h"

// Variables for button state management
unsigned long buttonPressStartTime = 0;
bool buttonActive = false;
bool longPressTriggered = false;

// Debounce handling
unsigned long lastDebounceTime = 0;
const unsigned long debounceDelay = 50;
int lastButtonState = HIGH;
int buttonState = HIGH;

void initInput() {
  Serial.println("[Input] Initializing Button on GPIO " + String(BUTTON_PIN));
  pinMode(BUTTON_PIN, INPUT_PULLUP);
}

void checkButton() {
  int reading = digitalRead(BUTTON_PIN);

  // Debounce logic
  if (reading != lastButtonState) {
    lastDebounceTime = millis();
  }

  if ((millis() - lastDebounceTime) > debounceDelay) {
    // If state has changed
    if (reading != buttonState) {
      buttonState = reading;

      // Button Pressed (Active LOW)
      if (buttonState == LOW) {
        buttonPressStartTime = millis();
        buttonActive = true;
        longPressTriggered = false;
        Serial.println("Button Pressed");
      } 
      // Button Released
      else {
        if (buttonActive) {
          unsigned long duration = millis() - buttonPressStartTime;
          
          if (!longPressTriggered) {
             // Short Press Action (< 1s approx, but effectively just "not long")
             // Note: If long press duration is 2s, anything shorter triggers here
             // strictly speaking: if duration < LONG_PRESS_DURATION
             
             Serial.println("Short Press detected: " + String(duration) + "ms");
             
             // Short press: Reset Counter
             repCount = 0;
             shouldResetClient = true; // [NEW] Flag to reset Python client
             currentExercise = "READY";
             // [NEW] Return servo to center position when reset is pressed
             returnToCenter();
             if(isPaused) {
                 // Optional: Do we unpause on reset? User didn't specify.
                 // Let's keep it simple: Just reset counter.
                 currentFeedback = "Reset (Paused)";
             } else {
                 currentFeedback = "Reset!";
             }
             
             updateDisplay();
             // Optional: Flash LED to confirm
             setRGB(255, 255); // Yellow flash
             delay(200);
             updateLED(); // Restore state
          }
          
          buttonActive = false;
          Serial.println("Button Released");
        }
      }
    }
  }
  
  // Continuous check for Long Press while button is held
  if (buttonActive && !longPressTriggered) {
    if ((millis() - buttonPressStartTime) >= LONG_PRESS_DURATION) {
      longPressTriggered = true;
      Serial.println("Long Press detected!");
      
      // Long Press Action: Toggle Pause
      isPaused = !isPaused;
      
      if (isPaused) {
        Serial.println("System PAUSED");
        // Update display to show paused state immediately
         updateDisplay();
         setRGB(255, 255); // Yellow for paused? or just keep previous
      } else {
        Serial.println("System RESUMED");
        updateDisplay();
        updateLED(); 
      }
    }
  }

  lastButtonState = reading;
}
