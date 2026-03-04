#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\header\\network.h"
#ifndef NETWORK_H
#define NETWORK_H

void initWiFi();
void initServer();
void initWebSocket(); // Tracking channel (port 81)
void wsLoop();        // Call from main loop()
void handleRoot();
void handleStatus();
void handleFeedback();
void handleReset();
void handleDegree();
void handlePulse();
void handleRep();
void handleForm();
void handleCmd(); // [NEW]
void handleNotFound();

#endif
