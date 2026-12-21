// DRV8833 drive: two LEDC PWM pins per motor.
#include <Arduino.h>
#include "motors.h"
#include "config.h"
#include "settings.h"
#include "motion_logic.h"
using namespace mbot;

namespace {
int tgtL = 0, tgtR = 0;       // percent
int curL = 0, curR = 0;       // permille, ramped
uint32_t lastMs = 0;
bool locked = false, coasting = true;

struct Chan { int in1, in2; };
constexpr Chan chL{PIN_AIN1, PIN_AIN2}, chR{PIN_BIN1, PIN_BIN2};

// duty (permille, signed): >0 forward, <0 reverse. brake: both inputs high.
void drive(const Chan& c, int duty, bool invert, bool brake) {
  if (invert) duty = -duty;
  int a = 0, b = 0;   // LEDC duty (0..kPwmFull) for in1 / in2
  if (duty == 0) {
    a = b = brake ? kPwmFull : 0;
  } else {
    int mag = (iabs(duty) * kPwmFull) / 1000;
#if MBOT_SLOW_DECAY
    int pwmInv = kPwmFull - mag;                // PWM'd input is high during the OFF (brake) part
    if (duty > 0) { a = kPwmFull; b = pwmInv; } else { a = pwmInv; b = kPwmFull; }
#else
    if (duty > 0) { a = mag; b = 0; } else { a = 0; b = mag; }
#endif
  }
  ledcWrite(c.in1, a);
  ledcWrite(c.in2, b);
}

void writeBoth(bool brake) {
  drive(chL, curL, kInvertL, brake);
  drive(chR, curR, kInvertR, brake);
}
}  // namespace

namespace motors {

void begin() {
  ledcAttachChannel(PIN_AIN1, kPwmHz, kPwmBits, CH_AIN1);
  ledcAttachChannel(PIN_AIN2, kPwmHz, kPwmBits, CH_AIN2);
  ledcAttachChannel(PIN_BIN1, kPwmHz, kPwmBits, CH_BIN1);
  ledcAttachChannel(PIN_BIN2, kPwmHz, kPwmBits, CH_BIN2);
  coast();
  lastMs = millis();
}

void setTarget(int l, int r) { tgtL = l; tgtR = r; }

void setLocked(bool l) { if (l && !locked) coast(); locked = l; if (l) { tgtL = tgtR = 0; } }

void coast() { tgtL = tgtR = 0; curL = curR = 0; coasting = true; writeBoth(false); }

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
  int nl = rampStep(curL, wl, dt, kRampUpPerMs, kRampDownPerMs);
  int nr = rampStep(curR, wr, dt, kRampUpPerMs, kRampDownPerMs);
  if (nl != curL || nr != curR || coasting) {
    curL = nl; curR = nr; coasting = false;
    writeBoth(true);
  }
}

}  // namespace motors
