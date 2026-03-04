#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\header\\buzzer.h"
#ifndef BUZZER_H
#define BUZZER_H

void initBuzzer();
void buzzerOn();
void buzzerOff();
void buzzerBeep(unsigned int duration_ms);
void buzzerTone(unsigned int frequency, unsigned int duration_ms);
void buzzerBeepTone(unsigned int frequency, unsigned int duration_ms);

#endif
