#ifndef TRACKING_H
#define TRACKING_H

#include <Arduino.h>

void initTracking();
void updateTracking(int x, int width);
void returnToCenter();  // Return servo to center position (90°)
void setServoAngle(int angle); // [NEW] Manual control

#endif
