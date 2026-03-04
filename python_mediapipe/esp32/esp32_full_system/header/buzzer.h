#ifndef BUZZER_H
#define BUZZER_H

void initBuzzer();
void buzzerOn();
void buzzerOff();
void buzzerBeep(unsigned int duration_ms);
void buzzerTone(unsigned int frequency, unsigned int duration_ms);
void buzzerBeepTone(unsigned int frequency, unsigned int duration_ms);

#endif
