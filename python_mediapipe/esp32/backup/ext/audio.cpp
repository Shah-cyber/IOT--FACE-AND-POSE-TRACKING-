#include <Arduino.h>
#include "../header/audio.h"
#include "../header/config.h"
#include "../header/state.h"

void initAudio() {
  Serial.println("[2/4] Initializing DFPlayer...");
  dfSerial.begin(9600, SERIAL_8N1, DF_RX_PIN, DF_TX_PIN);
  pinMode(POT_PIN, INPUT); // [NEW] Configure Pot
  delay(500);
  
  if (dfPlayer.begin(dfSerial)) {
    Serial.println("✓ DFPlayer Mini Ready!");
    // Initial volume set from pot
    int val = analogRead(POT_PIN);
    int vol = map(val, 0, 4095, 0, 30);
    dfPlayer.volume(vol); 
    
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("Audio: OK");
    display.display();
  } else {
    Serial.println("✗ DFPlayer not found!");
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("Audio: ERROR");
    display.display();
  }
}

unsigned long lastVolCheck = 0;
int lastVol = -1;

void updateVolume() {
  // Check every 500ms to allow pot to settle
  if (millis() - lastVolCheck > 500) {
    int val = analogRead(POT_PIN);
    
    // Map 0-4095 (12-bit ADC) to 0-30 (DFPlayer Volume)
    // Add small deadzone at bottom (0-100 map to 0) to ensure silence is possible
    int currentVol = 0;
    if (val > 100) {
       currentVol = map(val, 100, 4095, 1, 30);
    }
    
    // Only update if changed by at least 2 steps (hysteresis) to avoid spamming
    if (abs(currentVol - lastVol) >= 2) {
       dfPlayer.volume(currentVol);
       Serial.println("Volume set to: " + String(currentVol));
       lastVol = currentVol;
    }
    
    lastVolCheck = millis();
  }
}

void playAudio() {
  // Audio file mapping:
  // 0001.mp3 = "Good form!"
  // 0002.mp3 = "Keep shoulder stable!"
  // 0003.mp3 = "Straighten your back!"
  // 0004.mp3 = "Go deeper!"
  // 0005.mp3 = "Great rep!"
  
  if (currentFeedback.indexOf("good") != -1 || currentFeedback.indexOf("Good") != -1 || currentFeedback.indexOf("OK") != -1) {
    dfPlayer.play(1);  // Good form!
  } else if (currentFeedback.indexOf("shoulder") != -1) {
    dfPlayer.play(2);  // Keep shoulder stable!
  } else if (currentFeedback.indexOf("back") != -1 || currentFeedback.indexOf("swing") != -1) {
    dfPlayer.play(3);  // Straighten your back!
  } else if (currentFeedback.indexOf("deep") != -1) {
    dfPlayer.play(4);  // Go deeper!
  } else if (currentFeedback.indexOf("rep") != -1) {
    dfPlayer.play(5);  // Great rep!
  }
}
