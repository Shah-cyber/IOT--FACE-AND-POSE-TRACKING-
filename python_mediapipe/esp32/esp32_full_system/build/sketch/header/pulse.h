#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\header\\pulse.h"
#ifndef PULSE_H
#define PULSE_H

#include <Arduino.h>
#include <Wire.h>
#include "MAX30100_PulseOximeter.h"

void initPulse();
void updatePulse();

#endif
