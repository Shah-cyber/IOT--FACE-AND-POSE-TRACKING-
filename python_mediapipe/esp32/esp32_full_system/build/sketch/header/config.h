#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\header\\config.h"
#ifndef CONFIG_H
#define CONFIG_H

#include <Arduino.h>
#include <IPAddress.h>

// ===== WiFi Configuration =====
extern const char* ssid;
extern const char* password;

// ===== SERVER CONFIGURATION =====
extern const char* server_ip;
extern const int server_port;

// Fixed IP Configuration
extern const IPAddress local_IP;
extern const IPAddress gateway;
extern const IPAddress subnet;

// ===== Pin Definitions =====
// RGB LED Pins (Common Cathode)
#define RGB_RED_PIN    25
#define RGB_GREEN_PIN  26

// Servo Configuration
#define SERVO_PIN 32  // Changed to 32 as confirmed by user

// Pulse Sensor Configuration (I2C) - MAX30100/MAX30102
#define PULSE_SDA 21
#define PULSE_SCL 22

// Button Configuration (moved from GPIO 27 to make room for buzzer)
#define BUTTON_PIN 4
#define LONG_PRESS_DURATION 2000

// Passive Buzzer Configuration (KY-006)
#define BUZZER_PIN 27
#define BUZZER_PWM_CHANNEL 0  // PWM channel for buzzer
#define BUZZER_FREQUENCY 2000  // Default frequency in Hz (2kHz)
#define BUZZER_VOLUME 50     // Volume (0-255): Higher = Louder. Recommended: 150-255

// OLED Display Configuration
#define SCREEN_WIDTH 128 // OLED display width, in pixels
#define SCREEN_HEIGHT 64 // OLED display height, in pixels
#define OLED_RESET    -1 // Reset pin # (or -1 if sharing Arduino reset pin)
#define SCREEN_ADDRESS 0x3c // I2C Address

// DFPlayer Pins
// DFPlayer Pins
#define DF_RX_PIN 16
#define DF_TX_PIN 17
#define POT_PIN 34 // [NEW] Potentiometer Input

#endif
