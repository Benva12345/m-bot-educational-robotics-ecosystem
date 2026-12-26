// DRV8833 drive: two LEDC PWM pins per motor.
#include <Arduino.h>
#include "motors.h"
#include "config.h"
#include "settings.h"
#include "motion_logic.h"
#include "sensors.h"
using namespace mbot;

namespace {
int tgtL = 0, tgtR = 0;       // percent
int curL = 0, curR = 0;       // permille, ramped
uint32_t lastMs = 0;
bool locked = false, coasting = true, carrying = false;
uint32_t carryAcc = 0;

struct Chan { int in1, in2; uint8_t ledc; int pwmPin; };   // pwmPin: pin currently owned by the LEDC channel (-1 = none)
Chan chL{PIN_AIN1, PIN_AIN2, CH_MOTL, -1}, chR{PIN_BIN1, PIN_BIN2, CH_MOTR, -1};

void setStatic(Chan& c, int pin, int level) {
  if (c.pwmPin == pin) { ledcDetach(pin); c.pwmPin = -1; }
  pinMode(pin, OUTPUT);
  digitalWrite(pin, level);
}
void setPwm(Chan& c, int pin, int duty) {
  if (c.pwmPin != pin) {
    if (c.pwmPin >= 0) { ledcDetach(c.pwmPin); c.pwmPin = -1; }
    ledcAttachChannel(pin, kPwmHz, kPwmBits, c.ledc);
    c.pwmPin = pin;
  }
  ledcWrite(pin, duty);
}

// duty (permille, signed): >0 forward, <0 reverse. brake: both inputs high. One input is always static,
// the other carries the PWM, so a single LEDC channel per motor is enough.
void drive(Chan& c, int duty, bool invert, bool brake) {
  if (invert) duty = -duty;
  if (duty == 0) {
    setStatic(c, c.in1, brake ? HIGH : LOW);
    setStatic(c, c.in2, brake ? HIGH : LOW);
    return;
  }
  int mag = (iabs(duty) * kPwmFull) / 1000;
  int pwmPin = duty > 0 ? c.in2 : c.in1;     // slow decay: PWM'd input high during the OFF (brake) part
  int stPin  = duty > 0 ? c.in1 : c.in2;
#if MBOT_SLOW_DECAY
  setStatic(c, stPin, HIGH);
  setPwm(c, pwmPin, kPwmFull - mag);
#else
  pwmPin = duty > 0 ? c.in1 : c.in2; stPin = duty > 0 ? c.in2 : c.in1;   // fast decay: PWM on the driven input
  setStatic(c, stPin, LOW);
  setPwm(c, pwmPin, mag);
#endif
}

void writeBoth(bool brake) {
  drive(chL, curL, kInvertL, brake);
  drive(chR, curR, kInvertR, brake);
}
}  // namespace

namespace motors {

void begin() {
  coast();
  lastMs = millis();
}

void setTarget(int l, int r) { tgtL = l; tgtR = r; }

void setLocked(bool l) { if (l && !locked) coast(); locked = l; if (l) { tgtL = tgtR = 0; } }

void coast() { tgtL = tgtR = 0; curL = curR = 0; coasting = true; writeBoth(false); }

void setCarrying(bool c) { carrying = c; }

void stop() { if (carrying) setTarget(0, 0); else stopNow(); }

void stopNow() { tgtL = tgtR = 0; curL = curR = 0; coasting = false; writeBoth(true); }

bool moving() { return curL != 0 || curR != 0; }

void update(uint32_t now) {
  uint32_t dt = now - lastMs;
  if (dt == 0) return;
  lastMs = now;
  if (dt > 50) dt = 50;
  if (locked) return;
  int wl = scaleSpeed(tgtL, g_cfg.trimL, g_cfg.maxspd);
  int wr = scaleSpeed(tgtR, g_cfg.trimR, g_cfg.maxspd);
  int lim = vbatDutyLimitPermille(sensors::battery.mv());   // keep motor voltage <= 6 V on fresh alkaline
  wl = wl * lim / 1000; wr = wr * lim / 1000;
  uint32_t n = dt;
  int up = kRampUpPerMs, down = kRampDownPerMs;
  if (carrying) { n = carryTicks(carryAcc, dt); up = down = kCarryStep; }
  int nl = rampStep(curL, wl, n, up, down);
  int nr = rampStep(curR, wr, n, up, down);
  if (nl != curL || nr != curR || coasting) {
    curL = nl; curR = nr; coasting = false;
    writeBoth(true);
  }
}

}  // namespace motors
