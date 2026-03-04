#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\ext\\display.cpp"
#include <Arduino.h>
#include "../header/display.h"
#include "../header/state.h"
#include "../header/config.h"

void initDisplay() {
  Serial.println("[1/4] Initializing OLED...");
  
  // --- DEBUG: Scan I2C ---
  Wire.begin();
  int nDevices = 0;
  Serial.println("I2C Scanner scanning...");
  for(byte address = 1; address < 127; address++ ) {
    Wire.beginTransmission(address);
    byte error = Wire.endTransmission();
    if (error == 0) {
      Serial.print("I2C device found at address 0x");
      if (address < 16) Serial.print("0");
      Serial.println(address, HEX);
      nDevices++;
    }
  }
  if (nDevices == 0) Serial.println("No I2C devices found!");
  else Serial.println("I2C Scan done.");
  // -----------------------
  
  // SSD1306_SWITCHCAPVCC = generate display voltage from 3.3V internally
  // For SH1106, use begin(i2c_addr, true) typically
  if(!display.begin(0x3c, true)) { 
    Serial.println(F("SH1106 allocation failed"));
    // Don't loop forever here in production if possible, but standard practice for critical display failure
    // We will just print error and continue, maybe system can still work blindly
  }

  display.clearDisplay();
  display.setTextSize(1);             // Normal 1:1 pixel scale
  display.setTextColor(SH110X_WHITE);        // Draw white text
  display.setCursor(0,0);             // Start at top-left corner
  display.println(F("ESP32 Posture"));
  display.println(F("Starting..."));
  display.display();
}

// [NEW] Draw checkmark icon for completion screen
void drawCheckmark(int x, int y, int size) {
  // Draw a checkmark using lines
  display.drawLine(x, y + size/2, x + size/3, y + size, SH110X_WHITE);
  display.drawLine(x + size/3, y + size, x + size, y, SH110X_WHITE);
  // Make it thicker
  display.drawLine(x, y + size/2 + 1, x + size/3, y + size + 1, SH110X_WHITE);
  display.drawLine(x + size/3, y + size + 1, x + size, y + 1, SH110X_WHITE);
}

// [NEW] Draw circle for completion animation
void drawSuccessCircle(int x, int y, int radius) {
  display.drawCircle(x, y, radius, SH110X_WHITE);
  display.drawCircle(x, y, radius - 1, SH110X_WHITE);
}

void updateDisplay() {
  display.clearDisplay();
  
  // [NEW] Check if session is complete - show celebration screen
  // Keep showing completion screen until auto-reset (10 seconds)
  if (sessionDone) {
    // Draw success circle
    drawSuccessCircle(64, 24, 20);
    
    // Draw checkmark inside circle
    drawCheckmark(54, 16, 20);
    
    // "COMPLETED!" text
    display.setTextSize(1);
    display.setTextColor(SH110X_WHITE);
    display.setCursor(28, 50);
    display.println(F("COMPLETED!"));
    
    // Show rep count if available
    if (repCount > 0) {
      display.setCursor(40, 0);
      display.print(F("Reps: "));
      display.print(repCount);
    }
    
    // Small stars decoration
    display.setCursor(10, 5);
    display.print(F("*"));
    display.setCursor(115, 5);
    display.print(F("*"));
    display.setCursor(5, 55);
    display.print(F("*"));
    display.setCursor(120, 55);
    display.print(F("*"));
    
    display.display();
    return;  // Don't show other screens while completed
  }
  
  // Check if paused
  if (isPaused) {
    display.setTextSize(2);
    display.setTextColor(SH110X_WHITE);
    display.setCursor(20, 10);
    display.println(F("PAUSED"));
    
    display.setTextSize(1);
    display.setCursor(20, 40);
    display.println(F("Press Button"));
    display.display();
    return;
  }
  
  // [NEW] Check if in rest mode - show countdown timer
  if (inRestMode) {
    display.setTextSize(1);
    display.setTextColor(SH110X_WHITE);
    display.setCursor(30, 0);
    display.println(F("REST MODE"));
    
    // Draw horizontal line
    display.drawLine(0, 12, 128, 12, SH110X_WHITE);
    
    // Large countdown number
    display.setTextSize(4);
    display.setCursor(45, 18);
    if (restTimeRemaining < 10) {
      display.setCursor(55, 18); // Center single digit
    }
    display.println(restTimeRemaining);
    
    // "seconds" label
    display.setTextSize(1);
    display.setCursor(40, 52);
    display.println(F("SECONDS"));
    
    // Set info at bottom
    display.setCursor(0, 56);
    display.print(F("Set "));
    display.print(currentSet);
    display.print(F("/"));
    display.print(totalSets);
    
    display.display();
    return;
  }
  
  // [FIX] READY screen should not show fake set counts
  if (currentExercise == "READY") {
    display.setTextColor(SH110X_WHITE);
    display.setTextSize(2);
    display.setCursor(0, 5);
    display.println(F("READY"));
    
    display.setTextSize(1);
    display.setCursor(80, 5);
    display.print(F("HR:")); display.println(heartRate);
    display.setCursor(80, 15);
    display.print(F("O2:")); display.print(spo2); display.println(F("%"));

    display.setTextSize(1);
    display.setCursor(0, 30);
    display.println(F("Open Web UI"));
    display.setCursor(0, 42);
    display.println(F("Select + GO"));
    
    display.display();
    return;
  }

  // --- Normal Operation ---
  display.setTextColor(SH110X_WHITE);
  
  // Line 1: Exercise Name + Set info
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(currentExercise);
  // Only show set indicator if we have valid session data
  if (totalSets > 0 && currentSet > 0) {
    display.setCursor(90, 0);
    display.print(F("S"));
    display.print(currentSet);
    display.print(F("/"));
    display.print(totalSets);
  }
  
  // Draw horizontal line
  display.drawLine(0, 10, 128, 10, SH110X_WHITE);
  
  // Line 2: Rep Counter (Large)
  display.setTextSize(2);
  display.setCursor(0, 16);
  display.print(F("Reps:"));
  display.print(repCount);
  
  // [NEW] Heart Rate on the right
  display.setTextSize(1);
  display.setCursor(90, 16);
  display.print(F("HR:")); 
  display.println(heartRate);
  
  display.setCursor(90, 26);
  display.print(F("O2:")); 
  display.print(spo2); 
  display.println(F("%"));

  // Line 3: Status with icon
  display.setTextSize(1);
  display.setCursor(0, 38);
  display.print(F("Form: "));
  if (postureGood) {
      display.println(F("[OK] GOOD"));
  } else {
      display.println(F("[X] BAD"));
  }
  
  // Line 4: Feedback (truncated if too long)
  display.setCursor(0, 52);
  String fb = currentFeedback;
  if (fb.length() > 21) {
    fb = fb.substring(0, 18) + "...";
  }
  display.println(fb);
  
  display.display();
}
