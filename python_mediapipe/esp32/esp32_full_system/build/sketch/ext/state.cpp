#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\ext\\state.cpp"
#include "../header/state.h"
#include "../header/config.h"

// ===== WiFi Configuration Declarations =====
const char* ssid = "B";     // From original file
const char* password = "123456789";    // From original file

// Fixed IP Configuration Declarations
const IPAddress local_IP(192, 168, 137, 50);
const IPAddress gateway(192, 168, 137, 1);
const IPAddress subnet(255, 255, 255, 0);

// ===== Hardware Objects =====
WebServer server(80);                 // HTTP server on port 80
// Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);
Adafruit_SH1106G display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);
// HardwareSerial dfSerial(2);           // Use Serial2 for DFPlayer
// DFRobotDFPlayerMini dfPlayer;

// ===== Server Configuration =====
const char* server_ip = "192.168.137.1";
const int server_port = 5000;

// ===== Global Variables =====
int repCount = 0;
String currentExercise = "READY";
String currentFeedback = "Waiting...";
bool postureGood = false;
bool isPaused = false;
bool shouldResetClient = false;
bool shouldNextSet = false; // [NEW]
bool inRestMode = false; // [NEW]
bool sessionDone = false; // [NEW]
int currentSet = 0; // [NEW] 0 until session starts
int totalSets = 0; // [NEW] 0 until session starts
int restTimeRemaining = 0; // [NEW] Synced rest timer from Python
unsigned long sessionDoneAtMs = 0; // [NEW] for auto-reset after completion

// ===== Sensor Data =====
int heartRate = 0;
int spo2 = 0;
