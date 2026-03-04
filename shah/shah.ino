#include <ESP32Servo.h>

#define SERVO_PIN 13

Servo myServo;

void setup() {
  Serial.begin(115200);
  delay(500);

  Serial.println("=== 0° / 90° / 180° Servo Test ===");

  myServo.attach(SERVO_PIN);
  delay(500);

  while(1){
    // Go to 0 degrees
  Serial.println("Moving to 0°");
  myServo.write(0);
  delay(2000);

  // Go to 90 degrees (center)
  Serial.println("Moving to 90°");
  myServo.write(90);
  delay(2000);

  // Go to 180 degrees
  Serial.println("Moving to 180°");
  myServo.write(180);
  delay(2000);
  }
  

  Serial.println("Done. Looping...");
}

void loop() {
  // Repeat forever
  // myServo.write(0);
  // delay(2000);

  // myServo.write(90);
  // delay(2000);

  // myServo.write(180);
  // delay(2000);
}
// #include <Arduino.h>
// #include <ESP32Servo.h>

// Servo myServo;

// const int SERVO_PIN = 13;

// // Start safe. You will test and adjust.
// int minPulse = 500;     // microseconds
// int maxPulse = 2500;    // microseconds

// int currentPulse = 1500;

// void printHelp() {
//   Serial.println("\n=== ESP32 Servo Pulse Tuner ===");
//   Serial.println("Send a number like: 1500  (microseconds)");
//   Serial.println("Or commands:");
//   Serial.println("  min 900   -> set minPulse");
//   Serial.println("  max 2100  -> set maxPulse");
//   Serial.println("  step 10   -> move +/-step with + or -");
//   Serial.println("  +         -> increase by step");
//   Serial.println("  -         -> decrease by step");
//   Serial.println("Current pulses are clamped between min and max.\n");
// }

// int stepSize = 10;

// void setup() {
//   Serial.begin(115200);
//   delay(300);

//   // ESP32Servo: set a refresh rate and attach with min/max pulse
//   myServo.setPeriodHertz(50); // standard 50Hz for servos
//   myServo.attach(SERVO_PIN, minPulse, maxPulse);

//   myServo.writeMicroseconds(currentPulse);

//   printHelp();

//   Serial.print("Attached servo on GPIO ");
//   Serial.println(SERVO_PIN);
//   Serial.print("Start pulse: ");
//   Serial.println(currentPulse);
//   Serial.print("minPulse: ");
//   Serial.println(minPulse);
//   Serial.print("maxPulse: ");
//   Serial.println(maxPulse);
// }

// String line;

// void applyPulse(int us) {
//   int clamped = constrain(us, minPulse, maxPulse);
//   currentPulse = clamped;
//   myServo.writeMicroseconds(currentPulse);

//   Serial.print("Pulse set: ");
//   Serial.print(us);
//   Serial.print(" -> clamped to ");
//   Serial.print(currentPulse);
//   Serial.println(" us");
// }

// void loop() {
//   while (Serial.available()) {
//     char c = (char)Serial.read();
//     if (c == '\r') continue;
//     if (c == '\n') {
//       line.trim();
//       if (line.length() == 0) { line = ""; return; }

//       // Commands
//       if (line.equalsIgnoreCase("help")) {
//         printHelp();
//       }
//       else if (line == "+") {
//         applyPulse(currentPulse + stepSize);
//       }
//       else if (line == "-") {
//         applyPulse(currentPulse - stepSize);
//       }
//       else if (line.startsWith("min")) {
//         int val = line.substring(3).toInt();
//         if (val > 0) {
//           minPulse = val;
//           // re-attach to update limits
//           myServo.detach();
//           myServo.attach(SERVO_PIN, minPulse, maxPulse);
//           Serial.print("minPulse updated: ");
//           Serial.println(minPulse);
//           applyPulse(currentPulse);
//         }
//       }
//       else if (line.startsWith("max")) {
//         int val = line.substring(3).toInt();
//         if (val > 0) {
//           maxPulse = val;
//           myServo.detach();
//           myServo.attach(SERVO_PIN, minPulse, maxPulse);
//           Serial.print("maxPulse updated: ");
//           Serial.println(maxPulse);
//           applyPulse(currentPulse);
//         }
//       }
//       else if (line.startsWith("step")) {
//         int val = line.substring(4).toInt();
//         if (val > 0) {
//           stepSize = val;
//           Serial.print("stepSize updated: ");
//           Serial.println(stepSize);
//         }
//       }
//       else {
//         // Assume it's a number pulse in microseconds
//         int us = line.toInt();
//         if (us > 0) applyPulse(us);
//         else Serial.println("Invalid input. Type 'help'.");
//       }

//       line = "";
//     } else {
//       line += c;
//       // prevent huge line
//       if (line.length() > 64) line = "";
//     }
//   }
// }
// #include <ESP32Servo.h>

// Servo myServo;
// const int servoPin = 32;
// const int testMin = 600;
// const int testMax = 2400;
// const int step = 10;
// const int pauseMs = 300;

// void setup() {
//   Serial.begin(115200);
//   myServo.attach(servoPin, testMin, testMax);
//   Serial.println("Interactive servo sweep.");
//   Serial.println("Commands: 'l' find left(min), 'r' find right(max)");
// }

// void loop() {
//   if (Serial.available()) {
//     char c = Serial.read();
//     if (c == 'l') findEndpoint(testMax, testMin, -step); // sweep down
//     if (c == 'r') findEndpoint(testMin, testMax, step);  // sweep up
//   }
//   delay(10);
// }

// void findEndpoint(int fromPulse, int toPulse, int stepDir) {
//   Serial.printf("Sweeping from %d to %d step %d. Press ENTER to mark position.\n", fromPulse, toPulse, stepDir);
//   for (int p = fromPulse; (stepDir>0? p<=toPulse : p>=toPulse); p += stepDir) {
//     myServo.writeMicroseconds(p);
//     Serial.printf("Pulse: %d\n", p);
//     // pause so you can see the motion
//     unsigned long start = millis();
//     while (millis() - start < pauseMs) {
//       if (Serial.available()) {
//         if (Serial.read() == '\n') {
//           Serial.printf("Marked endpoint at %d\n", p);
//           return;
//         }
//       }
//       delay(5);
//     }
//   }
//   Serial.println("Sweep finished without mark.");
// }
