// Production QC self-test. Entered by holding the button for 2 s within 5 s after power-up
// (holding it AT power-up would enter the ROM download mode: GPIO9 is the C3 boot strap).
// Results are also printed on the USB serial port as "FT ..." lines for a test fixture.
#include <Arduino.h>
#include "factory_test.h"
#include "config.h"
#include "motors.h"
#include "sensors.h"
#include "ultrasonic.h"
#include "led.h"
#include "piezo.h"
#include "button.h"
#include "power.h"
#include "settings.h"
#include "motion_logic.h"
#include "arm.h"
#include <Preferences.h>

namespace {
void tick() {                       // keep everything alive during waits
  uint32_t now = millis();
  power::feedWatchdog();
  sensors::update(now);
  ultra::update();
  button::update(now);
  piezo::update(now);
  motors::update(now);
  arm::update(now, 0, 0, isUsbPowerPresent());
  vTaskDelay(1);
}
void wait(uint32_t ms) { uint32_t t = millis(); while (millis() - t < ms) tick(); }
void beepWait(uint16_t hz, uint16_t ms) { piezo::beep(hz, ms); wait(ms + 40); }
void ft(const char* k, const char* v) { Serial.printf("FT %s %s\n", k, v); }
void ftn(const char* k, int v) { Serial.printf("FT %s %d\n", k, v); }

// Spin motors with a visible pattern; operator checks direction and that both wheels turn.
void motorStep(int l, int r, uint32_t ms) { motors::setTarget(l, r); wait(ms); motors::setTarget(0, 0); wait(350); }

bool waitDist() {
  led::setRaw(0, 255, 0);      // green = ultrasonic prompt
  int ok = 0;
  for (uint32_t t = millis(); millis() - t < 10000;) {
    tick();
    int d = ultra::distanceMm();
    ok = (d >= 20 && d <= 400) ? ok + 1 : 0;
    if (ok > 200) return true;      // ~200 loops stable: median already settled
    vTaskDelay(1);
  }
  return false;
}
bool waitLine(bool left) {
  led::setRaw(255, 255, 0);    // yellow = line sensor prompt
  wait(300);
  int base = left ? sensors::lineL() : sensors::lineR();
  for (uint32_t t = millis(); millis() - t < 10000;) {
    tick();
    int v = left ? sensors::lineL() : sensors::lineR();
    if (abs(v - base) >= 500) return true;
  }
  return false;
}
bool waitButton() {
  led::setRaw(255, 0, 0);      // red = button prompt
  while (button::pressed()) tick();
  for (uint32_t t = millis(); millis() - t < 10000;) { tick(); if (button::pressed()) return true; }
  return false;
}
}  // namespace

namespace factory {

void run() {
  Serial.println("FT BEGIN fw " MBOT_FW_VERSION);
  motors::coast();
  uint8_t fail = 0;            // first failure index, 0 = none
  uint8_t mask = 0;

  // 1. LED colours + buzzer pitches
  const uint8_t cols[4][3] = {{255,0,0},{0,255,0},{255,255,0},{0,0,0}};   // red, green, both, off (no blue LED on rev B)
  for (int i = 0; i < 4; ++i) { led::setRaw(cols[i][0], cols[i][1], cols[i][2]); beepWait(800 + 400 * i, 250); wait(150); }
  led::off();
  for (int f = 500; f <= 3000; f += 250) beepWait(f, 40);

  // 2. Battery
  int mv = sensors::rawBatteryMv();
  ftn("BATT_MV", mv);
  bool usb = isUsbPowerPresent();
  ftn("USB", usb);
  bool battOk = (mv >= 4000 && mv <= 6800);
  if (!battOk && !fail) fail = 1;
  if (battOk) mask |= 1;

  // 3. Motors (skipped when locked: on USB the lock is by design; report so QC runs on battery)
  if (usb || mv < 4400) {
    ft("MOTORS", "SKIPPED(usb-or-lowbatt)");
  } else {
    led::setRaw(255, 128, 0);
    motorStep(50, 0, 700); motorStep(-50, 0, 700);     // left fwd/back
    motorStep(0, 50, 700); motorStep(0, -50, 700);     // right fwd/back
    motorStep(50, 50, 700); motorStep(-50, -50, 700);  // both
    ft("MOTORS", "RAN(operator verifies direction)");
  }

  // 3b. Servo arm (only if enabled): 0 -> 100 -> 0, operator checks lift and claw
  if (arm::enabled()) {
    if (usb || mv < 4400) ft("ARM", "SKIPPED(usb-or-lowbatt)");
    else {
      const uint32_t travel = 100000UL / g_cfg.armspd + 500;
      arm::command(0); wait(travel);
      arm::command(100); wait(travel);
      arm::command(0); wait(travel);
      ft("ARM", arm::brownout() ? "FAIL(vbat dip)" : "RAN(operator verifies lift and claw)");
    }
  }

  // 4. Ultrasonic
  ft("PROMPT", "hand 5-30cm in front of ultrasonic");
  bool usOk = waitDist();
  ftn("US_MM", ultra::distanceMm()); ft("US", usOk ? "PASS" : "FAIL");
  if (usOk) { mask |= 2; beepWait(1500, 80); } else if (!fail) fail = 2;

  // 5. Line sensors (cover each with white paper / finger)
  ft("PROMPT", "cover LEFT line sensor");
  bool lOk = waitLine(true);
  ftn("LINE_L", sensors::lineL()); ft("LINE_L", lOk ? "PASS" : "FAIL");
  if (lOk) { mask |= 4; beepWait(1500, 80); } else if (!fail) fail = 3;
  ft("PROMPT", "cover RIGHT line sensor");
  bool rOk = waitLine(false);
  ftn("LINE_R", sensors::lineR()); ft("LINE_R", rOk ? "PASS" : "FAIL");
  if (rOk) { mask |= 8; beepWait(1500, 80); } else if (!fail) fail = 4;

  // 6. Button
  ft("PROMPT", "press button");
  bool bOk = waitButton();
  ft("BUTTON", bOk ? "PASS" : "FAIL");
  if (bOk) { mask |= 16; beepWait(1500, 80); } else if (!fail) fail = 5;

  // 7. Result: green + rising chirp = pass; red + N beeps = first failed step (1 batt, 2 us, 3 lineL, 4 lineR, 5 button)
  {
    Preferences p; p.begin("mbot", false); p.putUChar("qc", mask); p.end();
  }
  ftn("MASK", mask);
  if (!fail) {
    ft("RESULT", "PASS");
    led::setRaw(0, 255, 0);
    beepWait(1000, 120); beepWait(1500, 120); beepWait(2200, 250);
  } else {
    Serial.printf("FT RESULT FAIL step=%d\n", fail);
    led::setRaw(255, 0, 0);
    for (uint8_t i = 0; i < fail; ++i) { beepWait(400, 200); wait(200); }
  }
  // Wait for a button press, then reboot into normal mode.
  while (button::pressed()) tick();
  for (;;) { tick(); if (button::pressed()) break; }
  wait(100);
  ESP.restart();
  for (;;) {}
}

}  // namespace factory
