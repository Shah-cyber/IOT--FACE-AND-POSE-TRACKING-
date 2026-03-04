#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\header\\state.h"
#ifndef STATE_H
#define STATE_H

#include <Arduino.h>
#include <WebServer.h>
#include <Adafruit_GFX.h>
// #include <Adafruit_SSD1306.h>
#include <Adafruit_SH110X.h>
// #include <DFRobotDFPlayerMini.h>
#include <Wire.h>
// #include <HardwareSerial.h>
#include <WiFi.h>

// ===== Hardware Objects =====
extern WebServer server;
// extern Adafruit_SSD1306 display;
extern Adafruit_SH1106G display;
// extern HardwareSerial dfSerial;
// extern DFRobotDFPlayerMini dfPlayer;

// ===== Global Variables =====
extern int repCount;
extern String currentExercise;
extern String currentFeedback;
extern bool postureGood;
extern bool shouldResetClient;
extern bool isPaused; // [NEW]
extern bool inRestMode; // [NEW]
extern bool sessionDone; // [NEW]
extern bool shouldNextSet; // [NEW]
extern int currentSet; // [NEW]
extern int totalSets; // [NEW]
extern int restTimeRemaining; // [NEW] Synced rest timer from Python
extern unsigned long sessionDoneAtMs; // [NEW] for auto-reset after completion

// ===== Sensor Data =====
extern int heartRate;
extern int spo2;

#endif
